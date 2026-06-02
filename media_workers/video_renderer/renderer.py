"""
FFmpeg Video Renderer
Ghép audio + images → video MP4 với phụ đề tự động.
"""
import os
import json
import subprocess
import tempfile
from pathlib import Path
from typing import List, Optional
from loguru import logger


class VideoRenderer:
    """
    Pipeline render video hoàn chỉnh:
    1. Ghép N ảnh vào slideshow (each image = audio_duration / N seconds)
    2. Overlay audio track
    3. Burn-in subtitle (SRT)
    4. Output MP4 1080x1920 (vertical) hoặc 1920x1080 (horizontal)
    """

    def __init__(
        self,
        resolution: str = "vertical",   # vertical (9:16) | horizontal (16:9)
        fps: int = 30,
        video_bitrate: str = "4M",
        audio_bitrate: str = "192k",
        font_path: Optional[str] = None,
    ):
        self.resolution = resolution
        self.fps = fps
        self.video_bitrate = video_bitrate
        self.audio_bitrate = audio_bitrate
        self.font_path = font_path or "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

        if resolution == "vertical":
            self.width, self.height = 1080, 1920
        else:
            self.width, self.height = 1920, 1080

    def render(
        self,
        audio_path: str,
        image_paths: List[str],
        output_path: str,
        title: str = "",
        subtitle_text: Optional[str] = None,
        add_subtitles: bool = True,
        transition: str = "fade",      # fade | none
    ) -> str:
        """Main render method. Returns path to output video."""
        logger.info(f"🎬 Starting render: {len(image_paths)} images + audio → {output_path}")

        if not image_paths:
            raise ValueError("At least one image is required for rendering")
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio not found: {audio_path}")

        with tempfile.TemporaryDirectory() as tmpdir:
            # Step 1: Get audio duration
            audio_duration = self._get_duration(audio_path)
            logger.info(f"Audio duration: {audio_duration:.2f}s")

            # Step 2: Create SRT subtitle file if needed
            srt_path = None
            if add_subtitles and subtitle_text:
                srt_path = os.path.join(tmpdir, "subtitles.srt")
                self._generate_srt(subtitle_text, audio_duration, srt_path)

            # Step 3: Build FFmpeg command
            cmd = self._build_ffmpeg_cmd(
                audio_path=audio_path,
                image_paths=image_paths,
                audio_duration=audio_duration,
                output_path=output_path,
                srt_path=srt_path,
                tmpdir=tmpdir,
            )

            # Step 4: Execute FFmpeg
            logger.info(f"FFmpeg command: {' '.join(cmd[:8])}...")
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=600,
            )

            if result.returncode != 0:
                logger.error(f"FFmpeg stderr: {result.stderr[-2000:]}")
                raise RuntimeError(f"FFmpeg failed with code {result.returncode}")

        logger.info(f"✅ Video rendered successfully: {output_path}")
        return output_path

    def _get_duration(self, media_path: str) -> float:
        """Get media duration in seconds using ffprobe."""
        cmd = [
            "ffprobe", "-v", "quiet",
            "-print_format", "json",
            "-show_format",
            media_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        data = json.loads(result.stdout)
        return float(data["format"]["duration"])

    def _build_ffmpeg_cmd(
        self,
        audio_path: str,
        image_paths: List[str],
        audio_duration: float,
        output_path: str,
        srt_path: Optional[str],
        tmpdir: str,
    ) -> List[str]:
        """Construct complete FFmpeg command."""
        n = len(image_paths)
        image_duration = audio_duration / n

        # Build input flags for each image
        inputs = []
        for img in image_paths:
            inputs += ["-loop", "1", "-t", str(image_duration), "-i", img]

        # Build filter graph: scale + pad + concat
        filter_parts = []
        for i in range(n):
            filter_parts.append(
                f"[{i}:v]scale={self.width}:{self.height}:force_original_aspect_ratio=decrease,"
                f"pad={self.width}:{self.height}:(ow-iw)/2:(oh-ih)/2:color=black,"
                f"setsar=1[v{i}]"
            )

        concat_inputs = "".join(f"[v{i}]" for i in range(n))
        filter_parts.append(f"{concat_inputs}concat=n={n}:v=1:a=0[vout]")

        # Subtitle overlay
        final_video = "[vout]"
        if srt_path:
            # Escape path for FFmpeg filter
            escaped_srt = srt_path.replace("\\", "/").replace(":", "\\:")
            filter_parts.append(
                f"[vout]subtitles='{escaped_srt}':force_style='"
                f"FontSize=24,Outline=2,Shadow=1,Alignment=2,MarginV=50,"
                f"PrimaryColour=&H00FFFFFF&,OutlineColour=&H00000000&"
                f"'[vsub]"
            )
            final_video = "[vsub]"

        filter_complex = ";".join(filter_parts)

        cmd = [
            "ffmpeg", "-y",
            *inputs,
            "-i", audio_path,
            "-filter_complex", filter_complex,
            "-map", final_video,
            "-map", f"{n}:a",
            "-c:v", "libx264",
            "-preset", "fast",
            "-b:v", self.video_bitrate,
            "-c:a", "aac",
            "-b:a", self.audio_bitrate,
            "-shortest",
            "-movflags", "+faststart",
            "-r", str(self.fps),
            output_path
        ]
        return cmd

    def _generate_srt(self, text: str, duration: float, output_path: str):
        """Generate SRT subtitle file by splitting script into timed blocks."""
        words = text.split()
        if not words:
            return

        # ~2.5 words per second → split into blocks
        words_per_block = max(5, int(2.5 * 4))   # ~4 second blocks
        blocks = [words[i:i + words_per_block] for i in range(0, len(words), words_per_block)]
        block_duration = duration / max(len(blocks), 1)

        srt_content = []
        for i, block in enumerate(blocks):
            start = i * block_duration
            end = min((i + 1) * block_duration, duration)
            srt_content.append(
                f"{i + 1}\n"
                f"{self._format_srt_time(start)} --> {self._format_srt_time(end)}\n"
                f"{' '.join(block)}\n"
            )

        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(srt_content))

    @staticmethod
    def _format_srt_time(seconds: float) -> str:
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = int(seconds % 60)
        ms = int((seconds - int(seconds)) * 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


class ThumbnailGenerator:
    """Generate eye-catching thumbnails using FFmpeg and text overlays."""

    def create_thumbnail(
        self,
        background_image: str,
        text: str,
        output_path: str,
        font_size: int = 72,
    ) -> str:
        cmd = [
            "ffmpeg", "-y",
            "-i", background_image,
            "-vf", (
                f"scale=1280:720,"
                f"drawtext=text='{text}':"
                f"fontsize={font_size}:"
                f"fontcolor=white:"
                f"x=(w-text_w)/2:"
                f"y=(h-text_h)/2:"
                f"borderw=3:"
                f"bordercolor=black"
            ),
            "-frames:v", "1",
            output_path
        ]
        result = subprocess.run(cmd, capture_output=True, timeout=30)
        if result.returncode != 0:
            raise RuntimeError("Thumbnail generation failed")
        return output_path
