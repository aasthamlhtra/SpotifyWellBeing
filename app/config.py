from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # Spotify
    spotify_client_id: str = ""
    spotify_client_secret: str = ""
    spotify_redirect_uri: str = "http://127.0.0.1:8000/auth/callback"
    spotify_auth_url: str = "https://accounts.spotify.com/authorize"
    spotify_token_url: str = "https://accounts.spotify.com/api/token"
    spotify_api_base_url: str = "https://api.spotify.com/v1"
    spotify_scopes: str = (
        "user-read-email user-read-private user-top-read user-read-recently-played"
    )

    # Database
    database_url: str = "postgresql+asyncpg://postgres:password@localhost:5432/spotify_wellness"

    # OpenAI / LLM
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    # App
    secret_key: str = "changeme"
    environment: str = "development"
    cookie_name: str = "spotify_access_token"
    cookie_max_age: int = 3600


settings = Settings()
