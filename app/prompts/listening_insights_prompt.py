def build_insights_prompt(user_data: dict) -> str:
    tracks = "\n".join(
        f"  {i+1}. {t.get('name', 'Unknown')} — "
        f"{', '.join(a['name'] for a in t.get('artists', []))}"
        for i, t in enumerate(user_data.get("top_tracks", [])[:20])
    )
    artists = "\n".join(
        f"  {i+1}. {a.get('name', 'Unknown')} "
        f"[{', '.join(a.get('genres', [])[:3])}]"
        for i, a in enumerate(user_data.get("top_artists", [])[:10])
    )

    return f"""You are a compassionate music therapist and behavioral analyst.
Analyze the following Spotify listening data and provide thoughtful insights.

User name: {user_data.get('user_name', 'Listener')}

Top tracks:
{tracks}

Top artists:
{artists}

Return ONLY a valid JSON object with exactly these four keys:
- "music_personality": A short paragraph describing the listener's musical identity based on \
their genre preferences, artist choices, and listening diversity.
- "listening_patterns": Observations about genres, tempo variety, repeated artists, or shifts \
in musical energy that might indicate how the listener engages with music over time.
- "mood_indicators": A detailed paragraph on the emotional themes in the music. Discuss possible \
mood signals such as calmness, nostalgia, motivation, melancholy, reflection, or high energy. \
Mention how tempo, lyrical themes, genre, or repetition might point toward certain emotional \
states or needs. Frame all interpretations as possibilities, not conclusions. Highlight any \
contrasts or shifts in emotional tone.
- "reflection": A warm, empathetic reflection that a therapist could use as a starting point \
for conversation with the listener.

Guidelines:
- Do NOT make medical, psychological, or diagnostic claims.
- Present insights as observations and hypotheses, not facts.
- Avoid labeling the user with disorders or conditions.
- Focus on patterns in mood, emotional tone, and musical energy.
- Keep the tone empathetic, neutral, and supportive.
- The goal is to support therapeutic discussion, not to evaluate or judge the user.

Respond ONLY with a valid JSON object. No markdown, no code fences, no extra text.
"""
