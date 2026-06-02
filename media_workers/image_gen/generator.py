"""
Image Generator
Hỗ trợ: Stable Diffusion (self-hosted), DALL-E 3, hoặc placeholder (dev mode).
"""
import os
import re
import base64
import requests
from pathlib import Path
from typing import List, Optional
from loguru import logger


class ImageGenerator:
    """
    Tạo ảnh nền cho video từ script.
    Tự động chia script thành N scene → generate ảnh tương ứng.
    """

    def __init__(self):
        self.provider = os.getenv("IMAGE_GEN_PROVIDER", "stable_diffusion")
        self.sd_url = os.getenv("STABLE_DIFFUSION_URL", "http://stable-diffusion:7860")
        self.openai_key = os.getenv("OPENAI_API_KEY", "")

    def generate_batch(
        self,
        topic: str,
        script: str,
        output_dir: str,
        count: int = 5,
    ) -> List[str]:
        """
        Split script into N scenes → generate 1 image per scene.
        Returns list of saved image paths.
        """
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        prompts = self._extract_scene_prompts(topic, script, count)
        image_paths = []

        for i, prompt in enumerate(prompts):
            output_path = os.path.join(output_dir, f"scene_{i:02d}.png")
            try:
                if self.provider == "stable_diffusion":
                    self._generate_sd(prompt, output_path)
                elif self.provider == "dalle":
                    self._generate_dalle(prompt, output_path)
                else:
                    self._generate_placeholder(prompt, output_path, i)

                image_paths.append(output_path)
                logger.info(f"✅ Image {i+1}/{len(prompts)}: {output_path}")
            except Exception as e:
                logger.warning(f"Image gen failed for scene {i}: {e}. Using placeholder.")
                self._generate_placeholder(prompt, output_path, i)
                image_paths.append(output_path)

        return image_paths

    def _extract_scene_prompts(self, topic: str, script: str, count: int) -> List[str]:
        """Split script into equal chunks, convert each to an image prompt."""
        sentences = re.split(r'[.!?]+', script)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 10]

        if not sentences:
            return [f"cinematic photo: {topic}" for _ in range(count)]

        chunk_size = max(1, len(sentences) // count)
        chunks = [sentences[i:i + chunk_size] for i in range(0, len(sentences), chunk_size)]

        prompts = []
        for chunk in chunks[:count]:
            scene_text = " ".join(chunk)[:200]
            prompt = (
                f"cinematic photo, {topic}, "
                f"{scene_text}, "
                f"8K ultra detailed, professional photography, "
                f"vibrant colors, soft bokeh background, no text, no watermark"
            )
            prompts.append(prompt)

        # Pad if needed
        while len(prompts) < count:
            prompts.append(f"cinematic photo about {topic}, 8K ultra detailed, professional")

        return prompts[:count]

    def _generate_sd(self, prompt: str, output_path: str):
        """Call Stable Diffusion WebUI API (AUTOMATIC1111 compatible)."""
        payload = {
            "prompt": prompt,
            "negative_prompt": (
                "text, watermark, logo, blurry, ugly, deformed, "
                "low quality, worst quality, nsfw, violence"
            ),
            "steps": 20,
            "width": 1080,
            "height": 1920,
            "cfg_scale": 7,
            "sampler_name": "DPM++ 2M Karras",
        }
        response = requests.post(
            f"{self.sd_url}/sdapi/v1/txt2img",
            json=payload,
            timeout=120
        )
        response.raise_for_status()
        data = response.json()

        img_b64 = data["images"][0]
        img_bytes = base64.b64decode(img_b64)
        with open(output_path, "wb") as f:
            f.write(img_bytes)

    def _generate_dalle(self, prompt: str, output_path: str):
        """Call OpenAI DALL-E 3 API."""
        if not self.openai_key:
            raise RuntimeError("OpenAI API key not set for DALL-E")

        response = requests.post(
            "https://api.openai.com/v1/images/generations",
            headers={
                "Authorization": f"Bearer {self.openai_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": "dall-e-3",
                "prompt": prompt[:1000],
                "n": 1,
                "size": "1024x1792",   # Vertical for TikTok/Shorts
                "quality": "standard",
            },
            timeout=60
        )
        response.raise_for_status()
        image_url = response.json()["data"][0]["url"]

        img_response = requests.get(image_url, timeout=30)
        with open(output_path, "wb") as f:
            f.write(img_response.content)

    def _generate_placeholder(self, prompt: str, output_path: str, index: int):
        """
        Create a color-block placeholder image using FFmpeg.
        Used in dev mode or when API calls fail.
        """
        import subprocess
        colors = ["#1a1a2e", "#16213e", "#0f3460", "#533483", "#e94560"]
        color = colors[index % len(colors)]

        cmd = [
            "ffmpeg", "-y",
            "-f", "lavfi",
            "-i", f"color={color}:size=1080x1920:rate=1",
            "-frames:v", "1",
            output_path
        ]
        result = subprocess.run(cmd, capture_output=True, timeout=15)
        if result.returncode != 0:
            # Last resort: write a tiny black PNG
            _write_minimal_png(output_path)


def _write_minimal_png(path: str):
    """Write a 1x1 black PNG as last resort."""
    PNG_1X1 = bytes([
        0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A,
        0x00, 0x00, 0x00, 0x0D, 0x49, 0x48, 0x44, 0x52,
        0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x01,
        0x08, 0x02, 0x00, 0x00, 0x00, 0x90, 0x77, 0x53,
        0xDE, 0x00, 0x00, 0x00, 0x0C, 0x49, 0x44, 0x41,
        0x54, 0x08, 0xD7, 0x63, 0x60, 0x60, 0x60, 0x00,
        0x00, 0x00, 0x04, 0x00, 0x01, 0xA3, 0x97, 0xD9,
        0x00, 0x00, 0x00, 0x00, 0x49, 0x45, 0x4E, 0x44,
        0xAE, 0x42, 0x60, 0x82
    ])
    with open(path, "wb") as f:
        f.write(PNG_1X1)
