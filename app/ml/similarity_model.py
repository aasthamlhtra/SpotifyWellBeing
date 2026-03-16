import numpy as np

from app.ml.tfidf_vectorizer import GenreTfidfVectorizer
from app.utils.spotify_utils import (
    build_track_genre_doc,
    deduplicate_tracks,
    extract_artist_genre_map,
    extract_genre_frequency,
    get_top_genres,
)


GENRE_WEIGHT = 0.8
POPULARITY_WEIGHT = 0.2


def rank_candidates(
    top_tracks: list[dict],
    top_artists: list[dict],
    candidates: list[dict],
    max_results: int = 10,
) -> list[dict]:
    """
    Core ML ranking pipeline:
      1. Build user genre profile document.
      2. Build per-candidate genre documents.
      3. TF-IDF vectorise all documents.
      4. Cosine-similarity rank candidates against user profile.
      5. Blend with popularity signal.
      6. Return top-N ranked results.
    """
    known_ids = {t["id"] for t in top_tracks}
    artist_genre_map = extract_artist_genre_map(top_artists)
    genre_freq = extract_genre_frequency(top_artists)

    unique_candidates = deduplicate_tracks(candidates, known_ids)
    if not unique_candidates:
        return []

    # Enrich artist_genre_map with candidate track artists
    for track in unique_candidates:
        for artist in track.get("artists", []):
            if artist["id"] not in artist_genre_map:
                artist_genre_map[artist["id"]] = []

    # User profile document: genres repeated by frequency weight
    user_genre_doc = " ".join(
        " ".join([g] * cnt) for g, cnt in genre_freq.items()
    )

    cand_docs = [build_track_genre_doc(t, artist_genre_map) for t in unique_candidates]
    all_docs = [user_genre_doc] + cand_docs

    try:
        vectorizer = GenreTfidfVectorizer()
        tfidf_matrix = vectorizer.fit_transform(all_docs)
    except ValueError:
        return []

    user_vec = tfidf_matrix[0]
    cand_vecs = tfidf_matrix[1:]

    similarities = GenreTfidfVectorizer.cosine_similarities(user_vec, cand_vecs)
    popularities = np.array(
        [t.get("popularity", 0) / 100.0 for t in unique_candidates]
    )
    scores = GENRE_WEIGHT * similarities + POPULARITY_WEIGHT * popularities

    ranked_indices = np.argsort(scores)[::-1]
    results: list[dict] = []
    for idx in ranked_indices:
        track = unique_candidates[idx]
        results.append(
            {
                "track": track.get("name", "Unknown"),
                "artist": ", ".join(a["name"] for a in track.get("artists", [])),
                "score": float(round(scores[idx], 4)),
                "popularity": track.get("popularity", 0),
                "spotify_track_id": track.get("id"),
            }
        )
        if len(results) >= max_results:
            break

    return results
