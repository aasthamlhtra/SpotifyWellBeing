from fastapi import APIRouter, Cookie, HTTPException, Query
from fastapi.responses import RedirectResponse

from app.config import settings
from app.utils.auth_utils import build_spotify_auth_url, exchange_code_for_token

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login")
@router.get("/login")
async def login() -> RedirectResponse:
    """Redirect the user to Spotify's OAuth authorisation page."""
    url = build_spotify_auth_url()
    return RedirectResponse(url=url, status_code=302)


@router.get("/callback")
async def callback(
    code: str | None = Query(default=None),
    error: str | None = Query(default=None),
) -> RedirectResponse:
    """Handle the Spotify OAuth callback and set the access-token cookie."""
    if error:
        raise HTTPException(status_code=400, detail=f"Spotify OAuth error: {error}")
    if not code:
        raise HTTPException(status_code=400, detail="No authorization code received.")

    token_data = await exchange_code_for_token(code)
    access_token = token_data.get("access_token")
    if not access_token:
        raise HTTPException(status_code=400, detail="Token exchange failed.")

    response = RedirectResponse(url="/users/me", status_code=302)
    response.set_cookie(
        key=settings.cookie_name,
        value=access_token,
        httponly=True,
        secure=settings.environment == "production",
        samesite="lax",
        max_age=settings.cookie_max_age,
    )
    return response


@router.post("/logout")
@router.get("/logout")
async def logout() -> RedirectResponse:
    """Clear the access-token cookie and redirect to root."""
    response = RedirectResponse(url="/", status_code=302)
    response.delete_cookie(settings.cookie_name)
    return response
