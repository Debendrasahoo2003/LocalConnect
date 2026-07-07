from __future__ import annotations

from typing import Any, Optional

from app.core.config import settings
from app.models.notification import Notification
from app.models.safety_alert import SafetyAlert
from app.models.user import User
from app.services.base import BaseService


class EmailService(BaseService):
    def __init__(self, db: Any = None):
        super().__init__(db)

    async def send_email(
        self,
        to: str,
        subject: str,
        body: str,
        html: Optional[str] = None,
    ) -> None:
        import smtplib
        from email.mime.multipart import MIMEMultipart
        from email.mime.text import MIMEText

        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = settings.SMTP_FROM_EMAIL
        msg["To"] = to

        msg.attach(MIMEText(body, "plain"))
        if html:
            msg.attach(MIMEText(html, "html"))

        try:
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                if settings.SMTP_USER and settings.SMTP_PASSWORD:
                    server.starttls()
                    server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                server.sendmail(settings.SMTP_FROM_EMAIL, to, msg.as_string())
        except Exception:
            pass

    async def send_verification_email(self, user: User, token: str) -> None:
        subject = "Verify your email - LocalConnect"
        body = f"Hi {user.full_name},\n\nPlease verify your email by clicking this link: https://localconnect.app/verify-email?token={token}\n\nThis link expires in 24 hours."
        html = self._render_template("verify_email", {"user": user, "token": token})
        await self.send_email(user.email, subject, body, html)

    async def send_password_reset_email(self, user: User, token: str) -> None:
        subject = "Reset your password - LocalConnect"
        body = f"Hi {user.full_name},\n\nReset your password by clicking this link: https://localconnect.app/reset-password?token={token}\n\nThis link expires in 24 hours."
        html = self._render_template("reset_password", {"user": user, "token": token})
        await self.send_email(user.email, subject, body, html)

    async def send_welcome_email(self, user: User) -> None:
        subject = "Welcome to LocalConnect!"
        body = f"Hi {user.full_name},\n\nWelcome to LocalConnect! Start connecting with your neighborhood."
        html = self._render_template("welcome", {"user": user})
        await self.send_email(user.email, subject, body, html)

    async def send_notification_email(
        self, user: User, notification: Notification
    ) -> None:
        subject = notification.title
        body = notification.message
        await self.send_email(user.email, subject, body)

    async def send_invite_email(
        self,
        inviter_name: str,
        invitee_email: str,
        neighborhood_name: str,
        token: str,
    ) -> None:
        subject = f"{inviter_name} invited you to {neighborhood_name}"
        body = f"Join {neighborhood_name} on LocalConnect: https://localconnect.app/join?token={token}"
        await self.send_email(invitee_email, subject, body)

    async def send_otp_email(self, email: str, otp: str) -> None:
        subject = "Your OTP code - LocalConnect"
        body = f"Your OTP code is: {otp}\n\nThis code expires in 10 minutes."
        await self.send_email(email, subject, body)

    async def send_safety_alert_email(
        self, user: User, alert: SafetyAlert
    ) -> None:
        subject = f"Safety Alert: {alert.title}"
        body = f"{alert.description}\n\nSeverity: {alert.severity.value}"
        await self.send_email(user.email, subject, body)

    def _render_template(self, template_name: str, context: dict) -> str:
        return f"<html><body><h1>{template_name}</h1><pre>{context}</pre></body></html>"
