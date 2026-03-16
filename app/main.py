from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from app.api.auth_routes import router as auth_router
from app.api.data_routes import router as data_router
from app.api.insights_routes import router as insights_router
from app.api.recommendation_routes import router as recommendations_router
from app.api.user_routes import router as user_router
from app.db.session import engine
from app.db.base import Base


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on startup (use Alembic in production)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(
    title="Spotify Wellness Insights",
    description=(
        "An AI/ML-powered backend that collects Spotify listening data, "
        "engineers features, generates ML-based recommendations, and "
        "produces LLM-driven wellness insights."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth_router)
app.include_router(user_router)
app.include_router(data_router)
app.include_router(insights_router)
app.include_router(recommendations_router)


@app.get("/", include_in_schema=False)
async def root() -> RedirectResponse:
    return RedirectResponse(url="/docs")
