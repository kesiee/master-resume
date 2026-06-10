"""
Auth routes — thin proxy to Supabase Auth.
We don't handle passwords; Supabase does.
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, EmailStr
from supabase import Client

from app.core.auth import get_current_user, get_supabase_admin

router = APIRouter(prefix="/auth")


# ── Request / Response Schemas ────────────────────────────────

class SignUpRequest(BaseModel):
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


# ── Endpoints ─────────────────────────────────────────────────

@router.post("/signup", summary="Create a new user account")
def signup(body: SignUpRequest, supabase: Client = Depends(get_supabase_admin)):
    try:
        response = supabase.auth.sign_up({"email": body.email, "password": body.password})
        if response.user is None:
            raise HTTPException(status_code=400, detail="Signup failed — check email/password")
        return {
            "message": "Account created. Check your email to confirm.",
            "user_id": str(response.user.id),
            "email": response.user.email,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/login", summary="Login and get JWT tokens")
def login(body: LoginRequest, supabase: Client = Depends(get_supabase_admin)):
    try:
        response = supabase.auth.sign_in_with_password(
            {"email": body.email, "password": body.password}
        )
        session = response.session
        if session is None:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        return {
            "access_token": session.access_token,
            "refresh_token": session.refresh_token,
            "token_type": "bearer",
            "expires_in": session.expires_in,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid email or password")


@router.post("/logout", summary="Logout (invalidate current session)")
def logout(
    current_user: dict = Depends(get_current_user),
    supabase: Client = Depends(get_supabase_admin),
):
    try:
        supabase.auth.sign_out()
        return {"message": "Logged out successfully"}
    except Exception:
        return {"message": "Logged out"}


@router.post("/refresh", summary="Refresh access token")
def refresh_token(body: RefreshRequest, supabase: Client = Depends(get_supabase_admin)):
    try:
        response = supabase.auth.refresh_session(body.refresh_token)
        session = response.session
        if session is None:
            raise HTTPException(status_code=401, detail="Invalid refresh token")
        return {
            "access_token": session.access_token,
            "refresh_token": session.refresh_token,
            "token_type": "bearer",
            "expires_in": session.expires_in,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid refresh token")


@router.get("/me", summary="Get current user info")
def get_me(current_user: dict = Depends(get_current_user)):
    return current_user
