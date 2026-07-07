import logging
from typing import Optional

import socketio
from socketio import AsyncServer

from app.core.config import settings

logger = logging.getLogger(__name__)

sio: Optional[AsyncServer] = None

connected_users: dict[str, set[str]] = {}
user_sessions: dict[str, set[str]] = {}


def create_socketio_server() -> AsyncServer:
    global sio
    sio = AsyncServer(
        async_mode="asgi",
        cors_allowed_origins=settings.cors_origin_list,
        logger=logger,
        engineio_logger=logger if settings.DEBUG else None,
    )

    register_event_handlers()
    return sio


def get_sio() -> AsyncServer:
    global sio
    if sio is None:
        sio = create_socketio_server()
    return sio


def register_event_handlers() -> None:
    @sio.event  # type: ignore
    async def connect(sid: str, environ: dict) -> None:
        logger.info(f"Client connected: {sid}")

    @sio.event  # type: ignore
    async def disconnect(sid: str) -> None:
        user_id = None
        for uid, sessions in user_sessions.items():
            if sid in sessions:
                sessions.discard(sid)
                if not sessions:
                    user_id = uid
                    del user_sessions[uid]
                    if uid in connected_users:
                        del connected_users[uid]
                    await _broadcast_offline(uid)
                break
        logger.info(f"Client disconnected: {sid} (user: {user_id})")

    @sio.event  # type: ignore
    async def authenticate(sid: str, data: dict) -> None:
        user_id = data.get("user_id")
        if not user_id:
            await sio.emit("auth_error", {"message": "Missing user_id"}, to=sid)  # type: ignore
            return

        str_user_id = str(user_id)
        if str_user_id not in user_sessions:
            user_sessions[str_user_id] = set()
        user_sessions[str_user_id].add(sid)

        connected_users[str_user_id] = connected_users.get(str_user_id, set())
        connected_users[str_user_id].add(sid)

        await sio.save_session(sid, {"user_id": str_user_id})  # type: ignore
        await sio.emit("authenticated", {"user_id": str_user_id}, to=sid)  # type: ignore
        await _broadcast_online(str_user_id)

    @sio.event  # type: ignore
    async def join_room(sid: str, data: dict) -> None:
        room = data.get("room")
        if room:
            await sio.enter_room(sid, room)  # type: ignore
            await sio.emit("room_joined", {"room": room}, to=sid)  # type: ignore

    @sio.event  # type: ignore
    async def leave_room(sid: str, data: dict) -> None:
        room = data.get("room")
        if room:
            await sio.leave_room(sid, room)  # type: ignore
            await sio.emit("room_left", {"room": room}, to=sid)  # type: ignore

    @sio.event  # type: ignore
    async def typing_start(sid: str, data: dict) -> None:
        session = await sio.get_session(sid)  # type: ignore
        user_id = session.get("user_id")
        room = data.get("room")
        if room and user_id:
            await sio.emit(  # type: ignore
                "typing",
                {"user_id": user_id, "room": room},
                room=room,
                skip_sid=sid,
            )

    @sio.event  # type: ignore
    async def typing_stop(sid: str, data: dict) -> None:
        session = await sio.get_session(sid)  # type: ignore
        user_id = session.get("user_id")
        room = data.get("room")
        if room and user_id:
            await sio.emit(  # type: ignore
                "stop_typing",
                {"user_id": user_id, "room": room},
                room=room,
                skip_sid=sid,
            )

    @sio.event  # type: ignore
    async def send_message(sid: str, data: dict) -> None:
        session = await sio.get_session(sid)  # type: ignore
        user_id = session.get("user_id")
        room = data.get("room")
        message = data.get("message")
        if room and user_id and message:
            await sio.emit(  # type: ignore
                "new_message",
                {
                    "user_id": user_id,
                    "message": message,
                    "room": room,
                },
                room=room,
            )

    @sio.event  # type: ignore
    async def mark_read(sid: str, data: dict) -> None:
        session = await sio.get_session(sid)  # type: ignore
        user_id = session.get("user_id")
        room = data.get("room")
        if room and user_id:
            await sio.emit(  # type: ignore
                "read_receipt",
                {"user_id": user_id, "room": room},
                room=room,
                skip_sid=sid,
            )


async def _broadcast_online(user_id: str) -> None:
    if sio:
        await sio.emit("user_online", {"user_id": user_id})


async def _broadcast_offline(user_id: str) -> None:
    if sio:
        await sio.emit("user_offline", {"user_id": user_id})


async def send_notification(user_id: str, event: str, data: dict) -> None:
    if sio:
        await sio.emit(event, data, room=user_id)


async def is_user_online(user_id: str) -> bool:
    return user_id in user_sessions and bool(user_sessions[user_id])
