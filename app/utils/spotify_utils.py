def extract_artist_genre_map(top_artists: list[dict]) -> dict[str, list[str]]:
    """Map artist_id -> list of genre strings."""
    return {a["id"]: a.get("genres", []) for a in top_artists}


def extract_genre_frequency(top_artists: list[dict]) -> dict[str, int]:
    """Count genre occurrences across all top artists."""
    freq: dict[str, int] = {}
    for artist in top_artists:
        for genre in artist.get("genres", []):
            freq[genre] = freq.get(genre, 0) + 1
    return freq


def get_top_genres(genre_freq: dict[str, int], n: int = 5) -> list[str]:
    return sorted(genre_freq, key=genre_freq.get, reverse=True)[:n]  # type: ignore[arg-type]


def build_track_genre_doc(track: dict, artist_genre_map: dict[str, list[str]]) -> str:
    """
    Build a genre 'document' for a candidate track.
    Falls back to artist name tokens so the TF-IDF vectoriser always has input.
    """
    genres: list[str] = []
    for artist in track.get("artists", []):
        aid = artist.get("id", "")
        genres.extend(artist_genre_map.get(aid, []))
    if not genres:
        genres = [a["name"].lower().replace(" ", "_") for a in track.get("artists", [])]
    return " ".join(genres)


def deduplicate_tracks(
    candidates: list[dict], known_ids: set[str]
) -> list[dict]:
    seen: set[str] = set()
    unique: list[dict] = []
    for track in candidates:
        tid = track.get("id")
        if tid and tid not in known_ids and tid not in seen:
            seen.add(tid)
            unique.append(track)
    return unique
