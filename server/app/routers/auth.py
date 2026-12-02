"""Login, logout and the current-session endpoint."""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..config import SESSION_COOKIE_NAME
from ..models import User
from ..schemas import LoginInput
from ..security import (
    DUMMY_PASSWORD_HASH,
    cookie_max_age,
    create_session,
    get_current_user,
    get_db,
    revoke_all_user_sessions,
    revoke_session,
    verify_password,
)
from ..serializers import auth_user

router = APIRouter(prefix="/api", tags=["auth"])
logger = logging.getLogger("swstack.auth")


def _rate_limit_key(request: Request, email: str) -> str:
    client_host = request.client.host if request.client else "unknown"
    return f"{client_host}:{email.lower()}"


@router.post("/auth/login")
def login(
    payload: LoginInput,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> dict:
    email = payload.email.strip()
    password = payload.password
    if not email or not password:
        raise HTTPException(status_code=422, detail="请输入邮箱和密码")

    limiter = request.app.state.login_rate_limiter
    key = _rate_limit_key(request, email)
    retry_after = limiter.check_retry_after(key)
    if retry_after is not None:
        logger.warning("login_rate_limited email=%s key=%s", email.lower(), key)
        raise HTTPException(
            status_code=429,
            detail="登录尝试过于频繁, 请稍后再试",
            headers={"Retry-After": str(retry_after)},
        )

    user = db.scalar(
        select(User).where(func.lower(User.email) == email.lower())
    )
    stored_hash = user.password_hash if user is not None else DUMMY_PASSWORD_HASH
    password_ok = verify_password(password, stored_hash)
    if user is None or not password_ok:
        limiter.record_failure(key)
        logger.info("login_failed email=%s key=%s", email.lower(), key)
        raise HTTPException(status_code=401, detail="邮箱或密码错误")
    if user.status != "active":
        limiter.record_failure(key)
        logger.info("login_suspended user_id=%s key=%s", user.id, key)
        raise HTTPException(status_code=403, detail="账号已被停用, 请联系管理员")

    limiter.clear(key)
    token, _expires_at = create_session(db, user, payload.remember)
    db.commit()
    logger.info("login_succeeded user_id=%s", user.id)

    secure = request.app.state.settings.cookie_secure
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=token,
        max_age=cookie_max_age(payload.remember),
        httponly=True,
        samesite="lax",
        secure=secure,
        path="/",
    )
    return {"user": auth_user(user)}


@router.post("/auth/logout")
def logout(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> dict:
    revoke_session(db, request.cookies.get(SESSION_COOKIE_NAME))
    db.commit()
    response.delete_cookie(
        key=SESSION_COOKIE_NAME,
        path="/",
        secure=request.app.state.settings.cookie_secure,
        samesite="lax",
        httponly=True,
    )
    return {"success": True}


@router.post("/auth/logout-all")
def logout_all(
    request: Request,
    response: Response,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    revoked = revoke_all_user_sessions(db, user.id)
    db.commit()
    response.delete_cookie(
        key=SESSION_COOKIE_NAME,
        path="/",
        secure=request.app.state.settings.cookie_secure,
        samesite="lax",
        httponly=True,
    )
    return {"success": True, "revoked": revoked}


@router.get("/session/me")
def session_me(user: User = Depends(get_current_user)) -> dict:
    return auth_user(user)
