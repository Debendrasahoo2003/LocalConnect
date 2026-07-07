from __future__ import annotations

import secrets
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (
    BadRequestException,
    ConflictException,
    ForbiddenException,
    NotFoundException,
    UnauthorizedException,
)
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    generate_otp,
    hash_password,
    verify_password,
    create_email_verification_token,
    verify_email_verification_token,
)
from app.models.enums import UserRole
from app.models.session import Session as SessionModel
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.repositories.session_repository import SessionRepository
from app.repositories.device_repository import DeviceRepository
from app.schemas.auth import (
    GoogleAuthRequest,
    LoginRequest,
    SignupRequest,
    TokenResponse,
)
from app.services.base import BaseService
from app.services.email_service import EmailService


class AuthService(BaseService):
    def __init__(self, db: AsyncSession):
        super().__init__(db)
        self.user_repo = self._get_repo(UserRepository)
        self.session_repo = self._get_repo(SessionRepository)
        self.device_repo = self._get_repo(DeviceRepository)
        self.email_service = EmailService(db)

    async def signup(self, data: SignupRequest) -> User:
        existing = await self.user_repo.get_by_email(data.email)
        if existing:
            raise ConflictException("Email already registered")

        existing_username = await self.user_repo.get_by_username(data.username)
        if existing_username:
            raise ConflictException("Username already taken")

        self._validate_password_strength(data.password)

        user = await self.user_repo.create(
            email=data.email,
            username=data.username,
            full_name=data.full_name,
            hashed_password=hash_password(data.password),
            role=UserRole.RESIDENT,
        )
        await self.commit_and_refresh(user)

        token = create_email_verification_token(user.email)
        await self.email_service.send_verification_email(user, token)

        return user

    async def login(self, data: LoginRequest) -> TokenResponse:
        user = await self.user_repo.get_by_email(data.email)
        if not user:
            raise UnauthorizedException("Invalid email or password")

        if not user.is_active:
            raise ForbiddenException("Account is deactivated")

        if not verify_password(data.password, user.hashed_password):
            user.login_attempts += 1
            await self.db.commit()
            raise UnauthorizedException("Invalid email or password")

        user.login_attempts = 0
        user.last_login = datetime.now(timezone.utc)
        await self.db.commit()

        return self._create_tokens(user)

    async def google_login(self, data: GoogleAuthRequest) -> TokenResponse:
        from app.core.config import settings
        from jose import jwt, JWTError

        try:
            payload = jwt.decode(
                data.id_token,
                settings.GOOGLE_CLIENT_SECRET,
                algorithms=["RS256"],
                audience=settings.GOOGLE_CLIENT_ID,
            )
        except JWTError:
            raise UnauthorizedException("Invalid Google ID token")

        google_id = payload.get("sub")
        email = payload.get("email")
        full_name = payload.get("name", "")
        if not email:
            raise BadRequestException("Google account has no email")

        user = await self.user_repo.get_by_email(email)
        if not user:
            username = email.split("@")[0]
            existing = await self.user_repo.get_by_username(username)
            if existing:
                username = f"{username}_{secrets.token_hex(2)}"
            user = await self.user_repo.create(
                email=email,
                username=username,
                full_name=full_name,
                hashed_password=hash_password(secrets.token_urlsafe(32)),
                google_id=google_id,
                is_email_verified=True,
                email_verified_at=datetime.now(timezone.utc),
                role=UserRole.RESIDENT,
            )
            await self.commit_and_refresh(user)
        else:
            user.google_id = google_id
            user.last_login = datetime.now(timezone.utc)
            await self.db.commit()

        return self._create_tokens(user)

    async def refresh_token(self, refresh_token: str) -> TokenResponse:
        payload = decode_token(refresh_token)
        user_id = payload.get("sub")
        token_type = payload.get("type")

        if not user_id or token_type != "refresh":
            raise UnauthorizedException("Invalid or expired refresh token")

        user = await self.user_repo.get_by_id(UUID(user_id))
        if not user or not user.is_active:
            raise UnauthorizedException("User not found or inactive")

        return self._create_tokens(user)

    async def verify_email(self, token: str) -> User:
        email = verify_email_verification_token(token)
        if not email:
            raise BadRequestException("Invalid or expired verification token")

        user = await self.user_repo.get_by_email(email)
        if not user:
            raise NotFoundException("User not found")

        user.is_email_verified = True
        user.email_verified_at = datetime.now(timezone.utc)
        user.is_verified = True
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def forgot_password(self, email: str) -> None:
        user = await self.user_repo.get_by_email(email)
        if not user:
            return

        token = create_email_verification_token(email)
        await self.email_service.send_password_reset_email(user, token)

    async def reset_password(self, token: str, password: str) -> User:
        email = verify_email_verification_token(token)
        if not email:
            raise BadRequestException("Invalid or expired reset token")

        user = await self.user_repo.get_by_email(email)
        if not user:
            raise NotFoundException("User not found")

        self._validate_password_strength(password)
        user.hashed_password = hash_password(password)
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def otp_login(self, email: str, otp: str) -> TokenResponse:
        user = await self.user_repo.get_by_email(email)
        if not user:
            raise UnauthorizedException("Invalid email or OTP")

        if not user.is_active:
            raise ForbiddenException("Account is deactivated")

        stored_otp = getattr(user, "_otp_secret", None)
        if not stored_otp or stored_otp != otp:
            raise UnauthorizedException("Invalid OTP")

        user.last_login = datetime.now(timezone.utc)
        user._otp_secret = None
        await self.db.commit()

        return self._create_tokens(user)

    async def logout(self, refresh_token: str, all_devices: bool = False) -> None:
        if all_devices:
            payload = decode_token(refresh_token)
            user_id = payload.get("sub")
            if user_id:
                await self.session_repo.deactivate_all_user_sessions(UUID(user_id))
        else:
            await self.session_repo.deactivate_by_token(refresh_token)

    async def change_password(
        self, user_id: UUID, current_password: str, new_password: str
    ) -> None:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")

        if not verify_password(current_password, user.hashed_password):
            raise BadRequestException("Current password is incorrect")

        self._validate_password_strength(new_password)
        user.hashed_password = hash_password(new_password)
        await self.db.commit()

    def _create_tokens(self, user: User) -> TokenResponse:
        access_token = create_access_token(str(user.id))
        refresh_token = create_refresh_token(str(user.id))
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
        )

    def _generate_otp(self) -> str:
        return generate_otp(6)

    def _validate_password_strength(self, password: str) -> None:
        if len(password) < 8:
            raise BadRequestException("Password must be at least 8 characters")
        if not any(c.isupper() for c in password):
            raise BadRequestException(
                "Password must contain at least one uppercase letter"
            )
        if not any(c.islower() for c in password):
            raise BadRequestException(
                "Password must contain at least one lowercase letter"
            )
        if not any(c.isdigit() for c in password):
            raise BadRequestException("Password must contain at least one number")

    async def get_active_sessions(self, user_id: UUID) -> list:
        return await self.session_repo.get_active_sessions(user_id)

    async def terminate_session(self, session_id: UUID, user_id: UUID) -> None:
        session = await self.session_repo.get_by_id(session_id)
        if not session or session.user_id != user_id:
            raise NotFoundException("Session not found")
        session.is_active = False
        await self.db.commit()
