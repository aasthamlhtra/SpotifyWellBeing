from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser

from app.config import settings
from app.prompts.listening_insights_prompt import build_insights_prompt
from app.utils.json_parser import safe_parse_json


class InsightEngine:
    """LLM-powered listening insight generator."""

    def __init__(self) -> None:
        self._llm = ChatOpenAI(
            model=settings.openai_model,
            api_key=settings.openai_api_key,
            temperature=0.7,
        )
        self._chain = self._llm | StrOutputParser()

    async def generate(self, user_data: dict) -> dict:
        """
        Generate structured listening insights for a user.

        Args:
            user_data: dict with keys user_name, top_tracks, top_artists

        Returns:
            dict with keys: music_personality, listening_patterns,
                            mood_indicators, reflection
        """
        prompt = build_insights_prompt(user_data)
        raw = await self._chain.ainvoke(prompt)
        return safe_parse_json(raw)


# Module-level singleton (constructed on first import)
_engine: InsightEngine | None = None


def get_insight_engine() -> InsightEngine:
    global _engine
    if _engine is None:
        _engine = InsightEngine()
    return _engine
