import json
import re


def safe_parse_json(raw: str) -> dict:
    """
    Robustly parse a JSON string that may be wrapped in markdown code fences
    or contain leading/trailing whitespace.
    """
    # Strip markdown fences
    cleaned = raw.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    cleaned = cleaned.strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Attempt to extract first JSON object via regex
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass

    return {
        "music_personality": "Could not parse insights.",
        "listening_patterns": raw,
        "mood_indicators": "",
        "reflection": "",
    }
