from app.ml.similarity_model import rank_candidates
from app.services.spotify_client import SpotifyClient
from app.utils.spotify_utils import extract_genre_frequency, get_top_genres


class RecommendationEngine:
    """
    End-to-end recommendation pipeline:
      User Profile → Genre Extraction → Candidate Pool → TF-IDF → Cosine Similarity → Ranking
    """

    async def recommend(
        self,
        client: SpotifyClient,
        max_results: int = 10,
    ) -> list[dict]:
        top_tracks = await client.get_top_tracks(limit=50)
        top_artists = await client.get_top_artists(limit=20)

        if not top_tracks or not top_artists:
            return []

        genre_freq = extract_genre_frequency(top_artists)
        top_genres = get_top_genres(genre_freq, n=5)
        if not top_genres:
            return []

        # Build candidate pool
        candidates: list[dict] = []

        # Candidates from genre search
        for genre in top_genres:
            results = await client.search_tracks_by_genre(genre, limit=20)
            candidates.extend(results)

        # Candidates from top artists' own top tracks
        for artist in top_artists[:5]:
            tracks = await client.get_artist_top_tracks(artist["id"])
            candidates.extend(tracks)

        return rank_candidates(
            top_tracks=top_tracks,
            top_artists=top_artists,
            candidates=candidates,
            max_results=max_results,
        )
