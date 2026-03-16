"""
Shared pytest fixtures and configuration.
"""
import os
import pytest

# Ensure environment variables are set for tests that import config
os.environ.setdefault("SPOTIFY_CLIENT_ID", "test_client_id")
os.environ.setdefault("SPOTIFY_CLIENT_SECRET", "test_client_secret")
os.environ.setdefault("OPENAI_API_KEY", "test_openai_key")
os.environ.setdefault(
    "DATABASE_URL",
    "postgresql+asyncpg://postgres:password@localhost:5432/spotify_wellness_test",
)
