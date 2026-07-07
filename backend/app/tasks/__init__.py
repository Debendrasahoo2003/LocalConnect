from __future__ import annotations

from celery import Celery

from app.core.config import settings

celery_app = Celery(
    "localconnect",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,
    task_soft_time_limit=15 * 60,
    worker_max_tasks_per_child=200,
)


@celery_app.task(name="send_email")
def send_email(to: str, subject: str, body: str) -> dict:
    import smtplib
    from email.mime.text import MIMEText

    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            if settings.SMTP_USER and settings.SMTP_PASSWORD:
                server.starttls()
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            msg = MIMEText(body)
            msg["Subject"] = subject
            msg["From"] = settings.SMTP_FROM_EMAIL
            msg["To"] = to
            server.sendmail(settings.SMTP_FROM_EMAIL, to, msg.as_string())
        return {"success": True, "to": to, "subject": subject}
    except Exception as e:
        return {"success": False, "to": to, "error": str(e)}


@celery_app.task(name="process_image")
def process_image(image_path: str) -> dict:
    from io import BytesIO
    from PIL import Image

    try:
        img = Image.open(image_path)
        thumbnail = img.copy()
        thumbnail.thumbnail((300, 300), Image.LANCZOS)
        thumb_path = image_path.replace(".", "_thumb.")
        thumbnail.save(thumb_path, quality=85)
        return {"success": True, "original": image_path, "thumbnail": thumb_path}
    except Exception as e:
        return {"success": False, "error": str(e)}


@celery_app.task(name="cleanup_expired_data")
def cleanup_expired_data() -> dict:
    from datetime import datetime, timezone, timedelta

    from app.core.database import sync_engine
    from app.models.session import Session
    from app.models.invitation import Invitation
    from app.models.notification import Notification
    from sqlalchemy import delete

    removed = {}
    with sync_engine.begin() as conn:
        cutoff = datetime.now(timezone.utc) - timedelta(days=30)
        result = conn.execute(
            delete(Session).where(Session.created_at < cutoff)
        )
        removed["sessions"] = result.rowcount

        result = conn.execute(
            delete(Invitation).where(Invitation.created_at < cutoff)
        )
        removed["invitations"] = result.rowcount

        result = conn.execute(
            delete(Notification).where(
                Notification.created_at < cutoff,
                Notification.is_read == True,
            )
        )
        removed["notifications"] = result.rowcount

    return {"success": True, "removed": removed}


@celery_app.task(name="aggregate_analytics")
def aggregate_analytics() -> dict:
    from datetime import datetime, timezone, timedelta
    from app.core.database import sync_engine
    from sqlalchemy import text

    with sync_engine.begin() as conn:
        result = conn.execute(
            text("""
                SELECT
                    COUNT(DISTINCT id) as dau,
                    DATE(created_at) as date
                FROM activity_logs
                WHERE created_at >= :cutoff
                GROUP BY DATE(created_at)
                ORDER BY date
            """),
            {"cutoff": datetime.now(timezone.utc) - timedelta(days=1)},
        )
        dau = result.rowcount

    return {"success": True, "dau": dau}
