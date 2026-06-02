"""
Faceless Video Agent: End-to-end pipeline for generating faceless video scripts.
Integrates LLM Router + RAG System for context-aware generation.
"""
import json
import re
from typing import Optional, Dict, Any
from loguru import logger

from ai_engine.llm_router.router import LLMRouter
from ai_engine.rag_system.rag import get_rag_system
from ai_engine.prompts.system_prompts import get_system_prompt


class FacelessVideoAgent:
    """
    Generates complete video packages:
    - Hook (first 3 seconds)
    - Full narration script  
    - SEO title & description
    - Tags
    - Thumbnail text
    """

    def __init__(self, settings):
        self.llm = LLMRouter(settings)
        self.rag = get_rag_system(settings.milvus_host, settings.milvus_port)

    async def generate_video_package(
        self,
        topic: str,
        channel_id: str,
        channel_niche: Optional[str] = None,
        platform: str = "youtube",
        duration_seconds: int = 60,
        style: str = "educational",
        language: str = "vi",
        extra_instructions: Optional[str] = None,
        system_prompt_override: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Full pipeline: RAG context → LLM script → structured output
        """
        logger.info(f"🎬 Generating video for topic: '{topic}' | Channel: {channel_id}")

        # 1. Retrieve channel context from RAG
        rag_context = self.rag.build_context_prompt(topic, channel_id)

        # 2. Build generation prompt
        word_count = int(duration_seconds * 150 / 60)
        system_prompt = get_system_prompt("faceless", system_prompt_override)

        prompt = f"""
Kênh niche: {channel_niche or 'General'}
Platform: {platform}
Ngôn ngữ: {language}
Độ dài video: {duration_seconds} giây (~{word_count} từ)
Style: {style}
{rag_context}

Tạo kịch bản video đầy đủ cho chủ đề: **{topic}**

{extra_instructions or ''}

Trả về kết quả là JSON hợp lệ CHÍNH XÁC theo format trong system prompt, không có bất kỳ text nào ngoài JSON.
"""

        # 3. Call LLM
        result = await self.llm.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            task_type="creative",
            max_tokens=2048,
            temperature=0.75,
        )

        # 4. Parse JSON response
        video_package = self._parse_json_response(result["text"])
        video_package["llm_metadata"] = {
            "provider": result.get("provider"),
            "model": result.get("model"),
            "cost_usd": result.get("cost_usd"),
            "latency_ms": result.get("latency_ms"),
        }

        # 5. Store script in RAG for future context
        script_text = video_package.get("script", "")
        if script_text:
            self.rag.store(
                text=script_text,
                channel_id=channel_id,
                content_type="script",
                metadata={"topic": topic, "platform": platform},
            )

        logger.info(f"✅ Video package generated: {video_package.get('title', 'N/A')}")
        return video_package

    def _parse_json_response(self, text: str) -> Dict[str, Any]:
        """Extract JSON from LLM response, with fallback."""
        # Try to extract JSON block
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass

        # Fallback: construct from raw text
        logger.warning("Could not parse JSON from LLM response, using raw text")
        return {
            "hook": text[:200] if len(text) > 200 else text,
            "script": text,
            "title": "Auto-generated Video",
            "description": text[:300],
            "tags": [],
            "thumbnail_text": "Watch Now",
        }

    async def close(self):
        await self.llm.close()


class SEOAgent:
    """Generates SEO-optimized blog articles."""

    def __init__(self, settings):
        self.llm = LLMRouter(settings)
        self.rag = get_rag_system(settings.milvus_host, settings.milvus_port)

    async def generate_article(
        self,
        keyword: str,
        channel_id: str,
        target_word_count: int = 1800,
        language: str = "vi",
        related_keywords: Optional[list] = None,
    ) -> Dict[str, Any]:
        rag_context = self.rag.build_context_prompt(keyword, channel_id)
        system_prompt = get_system_prompt("seo")

        prompt = f"""
Từ khóa chính: {keyword}
Từ khóa liên quan: {', '.join(related_keywords or [])}
Số từ mục tiêu: {target_word_count}
Ngôn ngữ: {language}
{rag_context}

Viết bài viết SEO đầy đủ. Trả về JSON theo format đã định nghĩa.
"""
        result = await self.llm.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            task_type="seo",
            max_tokens=4096,
            temperature=0.6,
        )

        article = self._parse_json_response(result["text"])
        article["llm_metadata"] = {
            "provider": result.get("provider"),
            "cost_usd": result.get("cost_usd"),
        }

        # Store in RAG
        self.rag.store(
            text=article.get("content", ""),
            channel_id=channel_id,
            content_type="article",
            metadata={"keyword": keyword},
            collection="seo_knowledge",
        )
        return article

    def _parse_json_response(self, text: str) -> Dict[str, Any]:
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass
        return {"title": keyword, "content": text, "meta_description": text[:155]}

    async def close(self):
        await self.llm.close()


class TrendHunterAgent:
    """Analyzes crawled trend data and scores content opportunities."""

    def __init__(self, settings):
        self.llm = LLMRouter(settings)

    async def analyze_trends(
        self,
        trend_data: list,
        channel_niche: str,
        channel_id: str,
    ) -> list:
        """Score and rank trends for a specific channel."""
        system_prompt = get_system_prompt("trend_hunter")

        prompt = f"""
Channel Niche: {channel_niche}

Xu hướng crawl được từ các platform:
{json.dumps(trend_data, ensure_ascii=False, indent=2)}

Phân tích và xếp hạng top 5 trend phù hợp nhất cho kênh này.
Trả về JSON array với format đã định nghĩa cho từng trend.
"""
        result = await self.llm.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            task_type="analysis",
            max_tokens=1024,
            temperature=0.5,
        )

        try:
            json_match = re.search(r'\[.*\]', result["text"], re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
        except Exception:
            pass
        return []

    async def close(self):
        await self.llm.close()
