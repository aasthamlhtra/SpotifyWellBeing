import math
from collections import Counter

from app.schemas.track_schema import ListeningFeatures


def compute_genre_distribution(top_artists: list[dict]) -> dict[str, float]:
    """Normalised genre frequency across user's top artists."""
    raw: dict[str, int] = {}
    for artist in top_artists:
        for genre in artist.get("genres", []):
            raw[genre] = raw.get(genre, 0) + 1
    total = sum(raw.values()) or 1
    return {g: round(cnt / total, 4) for g, cnt in raw.items()}


def compute_artist_frequency(top_tracks: list[dict]) -> dict[str, int]:
    """How many of the user's top tracks each artist appears in."""
    counter: Counter = Counter()
    for track in top_tracks:
        for artist in track.get("artists", []):
            counter[artist.get("name", "Unknown")] += 1
    return dict(counter.most_common(20))


def compute_listening_diversity_score(genre_distribution: dict[str, float]) -> float:
    """
    Normalised diversity score in [0, 1].
    Higher = more evenly spread across genres.
    Uses normalised Shannon entropy.
    """
    if not genre_distribution:
        return 0.0
    entropy = _shannon_entropy(list(genre_distribution.values()))
    max_entropy = math.log2(len(genre_distribution)) if len(genre_distribution) > 1 else 1.0
    return round(entropy / max_entropy, 4) if max_entropy > 0 else 0.0


def compute_genre_entropy(genre_distribution: dict[str, float]) -> float:
    """Raw Shannon entropy of genre distribution (bits)."""
    return round(_shannon_entropy(list(genre_distribution.values())), 4)


def _shannon_entropy(probabilities: list[float]) -> float:
    return -sum(p * math.log2(p) for p in probabilities if p > 0)


def compute_preference_drift(
    old_genres: dict[str, float],
    new_genres: dict[str, float],
) -> float:
    """
    Cosine-distance-based drift score between two genre distributions.
    0 = identical, 1 = completely different.
    """
    all_keys = set(old_genres) | set(new_genres)
    if not all_keys:
        return 0.0
    old_vec = [old_genres.get(k, 0.0) for k in all_keys]
    new_vec = [new_genres.get(k, 0.0) for k in all_keys]

    dot = sum(a * b for a, b in zip(old_vec, new_vec))
    mag_a = math.sqrt(sum(a ** 2 for a in old_vec))
    mag_b = math.sqrt(sum(b ** 2 for b in new_vec))
    if mag_a == 0 or mag_b == 0:
        return 1.0
    cosine_sim = dot / (mag_a * mag_b)
    return round(1.0 - cosine_sim, 4)


def engineer_features(
    top_tracks: list[dict],
    top_artists: list[dict],
) -> ListeningFeatures:
    genre_dist = compute_genre_distribution(top_artists)
    artist_freq = compute_artist_frequency(top_tracks)
    diversity = compute_listening_diversity_score(genre_dist)
    entropy = compute_genre_entropy(genre_dist)
    top_genres = sorted(genre_dist, key=genre_dist.get, reverse=True)[:10]  # type: ignore[arg-type]
    top_artists_list = list(artist_freq.keys())[:10]

    return ListeningFeatures(
        genre_distribution=genre_dist,
        artist_frequency=artist_freq,
        listening_diversity_score=diversity,
        genre_entropy=entropy,
        top_genres=top_genres,
        top_artists=top_artists_list,
    )
