"""
Unit tests for the ML recommendation pipeline.
Run with: pytest tests/test_recommendations.py -v
"""

import pytest
import numpy as np

from app.ml.similarity_model import rank_candidates
from app.ml.tfidf_vectorizer import GenreTfidfVectorizer
from app.utils.spotify_utils import (
    build_track_genre_doc,
    deduplicate_tracks,
    extract_artist_genre_map,
    extract_genre_frequency,
    get_top_genres,
)


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture
def top_artists():
    return [
        {"id": "a1", "name": "Artist One", "genres": ["indie pop", "dream pop", "shoegaze"]},
        {"id": "a2", "name": "Artist Two", "genres": ["indie pop", "alternative rock"]},
        {"id": "a3", "name": "Artist Three", "genres": ["electronic", "ambient"]},
    ]


@pytest.fixture
def top_tracks():
    return [
        {"id": "t1", "name": "Track One", "artists": [{"id": "a1", "name": "Artist One"}], "popularity": 70},
        {"id": "t2", "name": "Track Two", "artists": [{"id": "a2", "name": "Artist Two"}], "popularity": 65},
        {"id": "t3", "name": "Track Three", "artists": [{"id": "a3", "name": "Artist Three"}], "popularity": 55},
    ]


@pytest.fixture
def candidates():
    return [
        {"id": "c1", "name": "Cand One", "artists": [{"id": "a1", "name": "Artist One"}], "popularity": 80},
        {"id": "c2", "name": "Cand Two", "artists": [{"id": "a4", "name": "New Artist"}], "popularity": 40},
        {"id": "c3", "name": "Cand Three", "artists": [{"id": "a2", "name": "Artist Two"}], "popularity": 60},
        # Duplicate of known track — should be excluded
        {"id": "t1", "name": "Track One", "artists": [{"id": "a1", "name": "Artist One"}], "popularity": 70},
    ]


# ── Genre utility tests ───────────────────────────────────────────────────────

def test_extract_artist_genre_map(top_artists):
    gmap = extract_artist_genre_map(top_artists)
    assert gmap["a1"] == ["indie pop", "dream pop", "shoegaze"]
    assert gmap["a3"] == ["electronic", "ambient"]


def test_extract_genre_frequency(top_artists):
    freq = extract_genre_frequency(top_artists)
    assert freq["indie pop"] == 2
    assert freq["shoegaze"] == 1
    assert freq["electronic"] == 1


def test_get_top_genres(top_artists):
    freq = extract_genre_frequency(top_artists)
    top = get_top_genres(freq, n=3)
    assert top[0] == "indie pop"  # highest frequency
    assert len(top) == 3


def test_build_track_genre_doc(top_artists):
    artist_genre_map = extract_artist_genre_map(top_artists)
    track = {"artists": [{"id": "a1", "name": "Artist One"}, {"id": "a2", "name": "Artist Two"}]}
    doc = build_track_genre_doc(track, artist_genre_map)
    assert "indie pop" in doc
    assert "dream pop" in doc
    assert "alternative rock" in doc


def test_build_track_genre_doc_fallback():
    """Tracks with no genre data fall back to artist name tokens."""
    track = {"artists": [{"id": "unknown", "name": "My Band"}]}
    doc = build_track_genre_doc(track, {})
    assert "my_band" in doc


# ── Deduplication tests ───────────────────────────────────────────────────────

def test_deduplicate_tracks(top_tracks, candidates):
    known_ids = {t["id"] for t in top_tracks}
    unique = deduplicate_tracks(candidates, known_ids)
    ids = [t["id"] for t in unique]
    # t1 should be excluded (known track)
    assert "t1" not in ids
    assert "c1" in ids
    assert "c2" in ids
    assert "c3" in ids
    # No duplicates
    assert len(ids) == len(set(ids))


# ── TF-IDF vectorizer tests ───────────────────────────────────────────────────

def test_tfidf_vectorizer_fit_transform():
    docs = ["indie pop dream pop", "electronic ambient", "indie pop alternative rock"]
    vectorizer = GenreTfidfVectorizer()
    matrix = vectorizer.fit_transform(docs)
    assert matrix.shape[0] == 3
    assert matrix.shape[1] > 0


def test_cosine_similarities_same_doc():
    docs = ["indie pop dream pop", "indie pop dream pop", "electronic ambient"]
    vectorizer = GenreTfidfVectorizer()
    matrix = vectorizer.fit_transform(docs)
    sims = GenreTfidfVectorizer.cosine_similarities(matrix[0], matrix[1:])
    # First candidate (identical to user) should have similarity ~1.0
    assert sims[0] == pytest.approx(1.0, abs=1e-6)
    # Second candidate (different) should be < first
    assert sims[1] < sims[0]


def test_cosine_similarities_different_doc():
    docs = ["indie pop", "electronic ambient"]
    vectorizer = GenreTfidfVectorizer()
    matrix = vectorizer.fit_transform(docs)
    sims = GenreTfidfVectorizer.cosine_similarities(matrix[0], matrix[1:])
    assert sims[0] == pytest.approx(0.0, abs=1e-6)


# ── Full pipeline tests ───────────────────────────────────────────────────────

def test_rank_candidates_returns_results(top_tracks, top_artists, candidates):
    results = rank_candidates(top_tracks, top_artists, candidates, max_results=5)
    assert isinstance(results, list)
    assert len(results) > 0
    for r in results:
        assert "track" in r
        assert "artist" in r
        assert "score" in r
        assert 0.0 <= r["score"] <= 1.0


def test_rank_candidates_excludes_known_tracks(top_tracks, top_artists, candidates):
    results = rank_candidates(top_tracks, top_artists, candidates, max_results=10)
    returned_ids = {r.get("spotify_track_id") for r in results}
    known_ids = {t["id"] for t in top_tracks}
    assert returned_ids.isdisjoint(known_ids), "Known tracks leaked into recommendations"


def test_rank_candidates_respects_max_results(top_tracks, top_artists, candidates):
    results = rank_candidates(top_tracks, top_artists, candidates, max_results=2)
    assert len(results) <= 2


def test_rank_candidates_empty_candidates(top_tracks, top_artists):
    results = rank_candidates(top_tracks, top_artists, [], max_results=10)
    assert results == []


def test_rank_candidates_all_known(top_tracks, top_artists):
    # Candidates are the same as known tracks — all should be filtered out
    results = rank_candidates(top_tracks, top_artists, top_tracks, max_results=10)
    assert results == []
