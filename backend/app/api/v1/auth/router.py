from uuid import UUID
from fastapi import APIRouter, Depends, Query, Body
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.core.response import success_response, APIResponse
from app.schemas.auth import (
    SignupRequest,
    LoginRequest,
    TokenResponse,
    GoogleAuthRequest,
    RefreshTokenRequest,
    VerifyEmailRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    OTPRequest,
    LogoutRequest,
)
from app.schemas.user import ChangePasswordRequest
from app.services.auth_service import AuthService
from app.models.user import User

router = APIRouter()


@router.post("/signup", response_model=APIResponse, status_code=201)
async def signup(data: SignupRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    user = await service.signup(data)
    tokens = service._create_tokens(user)
    return success_response(data=tokens.model_dump(), message="Account created successfully")


@router.post("/login", response_model=APIResponse)
async def login(data: LoginRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    tokens = await service.login(data)
    return success_response(data=tokens.model_dump(), message="Login successful")


@router.post("/google", response_model=APIResponse)
async def google_auth(data: GoogleAuthRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    tokens = await service.google_login(data)
    return success_response(data=tokens.model_dump(), message="Google login successful")


@router.post("/refresh", response_model=APIResponse)
async def refresh_token(data: RefreshTokenRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    tokens = await service.refresh_token(data.refresh_token)
    return success_response(data=tokens.model_dump(), message="Token refreshed")


@router.post("/verify-email", response_model=APIResponse)
async def verify_email(data: VerifyEmailRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    await service.verify_email(data.token)
    return success_response(message="Email verified successfully")


@router.post("/resend-verification", response_model=APIResponse)
async def resend_verification(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    token = service._create_tokens(current_user)
    return success_response(message="Verification email sent")


@router.post("/forgot-password", response_model=APIResponse)
async def forgot_password(data: ForgotPasswordRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    await service.forgot_password(data.email)
    return success_response(message="Password reset email sent if account exists")


@router.post("/reset-password", response_model=APIResponse)
async def reset_password(data: ResetPasswordRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    await service.reset_password(data.token, data.password)
    return success_response(message="Password reset successfully")


@router.post("/otp/send", response_model=APIResponse)
async def send_otp(data: OTPRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    otp = service._generate_otp()
    await service.email_service.send_otp_email(data.email, otp)
    return success_response(message="OTP sent successfully")


@router.post("/otp/verify", response_model=APIResponse)
async def verify_otp(data: OTPRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    tokens = await service.otp_login(data.email, data.otp)
    return success_response(data=tokens.model_dump(), message="OTP verified successfully")


@router.post("/logout", response_model=APIResponse)
async def logout(data: LogoutRequest, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    await service.logout(data.refresh_token, data.all_devices)
    return success_response(message="Logged out successfully")


@router.get("/sessions", response_model=APIResponse)
async def list_sessions(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    sessions = await service.get_active_sessions(current_user.id)
    return success_response(data=[s.model_dump() for s in sessions])


@router.delete("/sessions/{session_id}", response_model=APIResponse)
async def terminate_session(session_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    await service.terminate_session(session_id, current_user.id)
    return success_response(message="Session terminated")


@router.post("/change-password", response_model=APIResponse)
async def change_password(data: ChangePasswordRequest, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    await service.change_password(current_user.id, data.current_password, data.new_password)
    return success_response(message="Password changed successfully")
