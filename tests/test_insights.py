"""
Unit tests for the LLM insight engine and feature engineering.
Run with: pytest tests/test_insights.py -v
"""

import json
import pytest

from app.utils.json_parser import safe_parse_json
from app.prompts.listening_insights_prompt import build_insights_prompt
from app.services.feature_engineering import (
    compute_genre_distribution,
    compute_artist_frequency,
    compute_listening_diversity_score,
    compute_genre_entropy,
    compute_preference_drift,
    engineer_features,
)


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture
def sample_user_data():
    return {
        "user_name": "Test User",
        "top_tracks": [
            {
                "name": "Song A",
                "artists": [{"id": "a1", "name": "Artist A"}],
                "popularity": 75,
            },
            {
                "name": "Song B",
                "artists": [{"id": "a2", "name": "Artist B"}, {"id": "a3", "name": "Artist C"}],
                "popularity": 60,
            },
        ],
        "top_artists": [
            {"id": "a1", "name": "Artist A", "genres": ["indie pop", "dream pop"]},
            {"id": "a2", "name": "Artist B", "genres": ["indie pop", "electronic"]},
            {"id": "a3", "name": "Artist C", "genres": ["ambient", "electronic"]},
        ],
    }


# ── JSON parser tests ─────────────────────────────────────────────────────────

def test_safe_parse_json_plain():
    raw = '{"music_personality": "Explorer", "listening_patterns": "Varied", "mood_indicators": "Calm", "reflection": "Open"}'
    result = safe_parse_json(raw)
    assert result["music_personality"] == "Explorer"
    assert result["reflection"] == "Open"


def test_safe_parse_json_with_code_fence():
    raw = '```json\n{"music_personality": "Dreamer", "listening_patterns": "Chill", "mood_indicators": "Mellow", "reflection": "Warm"}\n```'
    result = safe_parse_json(raw)
    assert result["music_personality"] == "Dreamer"


def test_safe_parse_json_with_plain_fence():
    raw = '```\n{"music_personality": "Adventurer", "listening_patterns": "Eclectic", "mood_indicators": "Energetic", "reflection": "Curious"}\n```'
    result = safe_parse_json(raw)
    assert result["music_personality"] == "Adventurer"


def test_safe_parse_json_with_surrounding_text():
    raw = 'Here is your insight:\n{"music_personality": "Night Owl", "listening_patterns": "Late", "mood_indicators": "Introspective", "reflection": "Thoughtful"}\nEnjoy!'
    result = safe_parse_json(raw)
    assert result["music_personality"] == "Night Owl"


def test_safe_parse_json_invalid_returns_fallback():
    raw = "This is not JSON at all."
    result = safe_parse_json(raw)
    assert "music_personality" in result
    assert result["listening_patterns"] == raw


def test_safe_parse_json_empty_string():
    result = safe_parse_json("")
    assert "music_personality" in result


# ── Prompt builder tests ──────────────────────────────────────────────────────

def test_build_insights_prompt_contains_user_name(sample_user_data):
    prompt = build_insights_prompt(sample_user_data)
    assert "Test User" in prompt


def test_build_insights_prompt_contains_tracks(sample_user_data):
    prompt = build_insights_prompt(sample_user_data)
    assert "Song A" in prompt
    assert "Song B" in prompt


def test_build_insights_prompt_contains_artists(sample_user_data):
    prompt = build_insights_prompt(sample_user_data)
    assert "Artist A" in prompt


def test_build_insights_prompt_contains_json_keys(sample_user_data):
    prompt = build_insights_prompt(sample_user_data)
    for key in ["music_personality", "listening_patterns", "mood_indicators", "reflection"]:
        assert key in prompt


def test_build_insights_prompt_no_diagnostic_language(sample_user_data):
    prompt = build_insights_prompt(sample_user_data)
    assert "diagnos" in prompt.lower()  # guideline about NOT making diagnoses
    assert "medical" in prompt.lower()


# ── Feature engineering tests ─────────────────────────────────────────────────

@pytest.fixture
def top_artists():
    return [
        {"id": "a1", "name": "Artist A", "genres": ["indie pop", "dream pop", "shoegaze"]},
        {"id": "a2", "name": "Artist B", "genres": ["indie pop", "alternative rock"]},
        {"id": "a3", "name": "Artist C", "genres": ["electronic", "ambient"]},
    ]


@pytest.fixture
def top_tracks():
    return [
        {"id": "t1", "name": "Track 1", "artists": [{"id": "a1", "name": "Artist A"}], "popularity": 80},
        {"id": "t2", "name": "Track 2", "artists": [{"id": "a1", "name": "Artist A"}], "popularity": 70},
        {"id": "t3", "name": "Track 3", "artists": [{"id": "a2", "name": "Artist B"}], "popularity": 65},
        {"id": "t4", "name": "Track 4", "artists": [{"id": "a3", "name": "Artist C"}], "popularity": 55},
    ]


def test_compute_genre_distribution_sums_to_one(top_artists):
    dist = compute_genre_distribution(top_artists)
    total = sum(dist.values())
    # Values are individually rounded to 4dp before summing, so allow slightly wider tolerance
    assert total == pytest.approx(1.0, abs=1e-2)


def test_compute_genre_distribution_most_common(top_artists):
    dist = compute_genre_distribution(top_artists)
    assert dist["indie pop"] > dist["shoegaze"]


def test_compute_genre_distribution_empty():
    dist = compute_genre_distribution([])
    assert dist == {}


def test_compute_artist_frequency(top_tracks):
    freq = compute_artist_frequency(top_tracks)
    assert freq["Artist A"] == 2
    assert freq["Artist B"] == 1


def test_compute_listening_diversity_score_uniform():
    """Uniform distribution should yield diversity score close to 1."""
    dist = {"genre_a": 0.25, "genre_b": 0.25, "genre_c": 0.25, "genre_d": 0.25}
    score = compute_listening_diversity_score(dist)
    assert score == pytest.approx(1.0, abs=1e-4)


def test_compute_listening_diversity_score_single():
    """Single genre should yield diversity score of 0."""
    dist = {"genre_a": 1.0}
    score = compute_listening_diversity_score(dist)
    assert score == 0.0


def test_compute_listening_diversity_score_empty():
    assert compute_listening_diversity_score({}) == 0.0


def test_compute_genre_entropy_positive(top_artists):
    dist = compute_genre_distribution(top_artists)
    entropy = compute_genre_entropy(dist)
    assert entropy > 0.0


def test_compute_preference_drift_identical():
    dist = {"indie pop": 0.5, "electronic": 0.5}
    drift = compute_preference_drift(dist, dist)
    assert drift == pytest.approx(0.0, abs=1e-4)


def test_compute_preference_drift_opposite():
    old = {"indie pop": 1.0}
    new = {"electronic": 1.0}
    drift = compute_preference_drift(old, new)
    assert drift == pytest.approx(1.0, abs=1e-4)


def test_compute_preference_drift_partial():
    old = {"indie pop": 0.5, "electronic": 0.5}
    new = {"indie pop": 0.8, "electronic": 0.2}
    drift = compute_preference_drift(old, new)
    assert 0.0 < drift < 1.0


def test_engineer_features_returns_all_fields(top_tracks, top_artists):
    features = engineer_features(top_tracks, top_artists)
    assert features.genre_distribution
    assert features.artist_frequency
    assert 0.0 <= features.listening_diversity_score <= 1.0
    assert features.genre_entropy >= 0.0
    assert len(features.top_genres) > 0
    assert len(features.top_artists) > 0


def test_engineer_features_top_genres_ordered(top_tracks, top_artists):
    features = engineer_features(top_tracks, top_artists)
    # "indie pop" is the most common genre — should appear first
    assert features.top_genres[0] == "indie pop"
