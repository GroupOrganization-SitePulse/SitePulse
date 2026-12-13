"""Идентификация анонимного посетителя: его UUID хранится в cookie."""

import uuid
from collections.abc import Awaitable, Callable, MutableMapping
from typing import Any, cast

from sitepulse.core.config import Environment, Settings

type Scope = MutableMapping[str, Any]
type Message = MutableMapping[str, Any]
type Receive = Callable[[], Awaitable[Message]]
type Send = Callable[[Message], Awaitable[None]]
type ASGIApp = Callable[[Scope, Receive, Send], Awaitable[None]]

GUEST_COOKIE_NAME = "sitepulse_guest"
GUEST_STATE_KEY = "guest_id"


def _read_guest_id(scope: Scope) -> uuid.UUID | None:
    headers = cast(list[tuple[bytes, bytes]], scope.get("headers", []))

    for header_name, header_value in headers:
        if header_name != b"cookie":
            continue

        for part in header_value.decode("latin-1").split(";"):
            name, separator, value = part.strip().partition("=")

            if separator and name == GUEST_COOKIE_NAME:
                try:
                    return uuid.UUID(value)
                except ValueError:
                    return None

    return None


def _build_set_cookie(guest_id: uuid.UUID, settings: Settings) -> bytes:
    parts = [
        f"{GUEST_COOKIE_NAME}={guest_id}",
        f"Max-Age={settings.security.guest_cookie_max_age}",
        "Path=/",
        "HttpOnly",
        "SameSite=Lax",
    ]

    if settings.app_environment is Environment.PRODUCTION:
        parts.append("Secure")

    return "; ".join(parts).encode("latin-1")


class GuestIdentityMiddleware:
    """Кладёт UUID гостя в ``request.state.guest_id``.

    Новому посетителю генерирует UUID и сохраняет его в cookie,
    у вернувшегося берёт UUID из cookie.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        guest_id = _read_guest_id(scope)
        set_cookie: bytes | None = None

        if guest_id is None:
            guest_id = uuid.uuid4()
            settings = cast(Settings, scope["app"].state.settings)
            set_cookie = _build_set_cookie(guest_id, settings)

        scope.setdefault("state", {})[GUEST_STATE_KEY] = guest_id

        async def send_with_cookie(message: Message) -> None:
            if set_cookie is not None and message["type"] == "http.response.start":
                headers = [*message.get("headers", []), (b"set-cookie", set_cookie)]
                message = {**message, "headers": headers}

            await send(message)

        await self.app(scope, receive, send_with_cookie)
