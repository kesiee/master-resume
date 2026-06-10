"""
Authentication middleware.
Validates Supabase JWTs on every protected endpoint.
"""
from fastapi import Depends, HTTPException, Header
from supabase import create_client, Client
from app.config import settings

# Admin client — uses service key, server-side only, never expose to clients
_supabase_admin: Client = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY)


def get_supabase_admin() -> Client:
    """Returns the admin Supabase client (service key)."""
    return _supabase_admin


async def get_current_user(authorization: str = Header(None)) -> dict:
    """
    FastAPI dependency — validates Bearer JWT and returns user dict.

    Usage:
        @router.get("/protected")
        async def endpoint(current_user: dict = Depends(get_current_user)):
            user_id = current_user["id"]
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")

    token = authorization.split(" ", 1)[1].strip()

    try:
        response = _supabase_admin.auth.get_user(token)
        user = response.user
        if user is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return {"id": str(user.id), "email": user.email}
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
