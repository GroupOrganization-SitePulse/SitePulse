"""Идентификация анонимных посетителей (гостей).

Комментарии и жалобы в SitePulse оставляют без регистрации, но у каждой записи есть
``author_id`` (UUID). Чтобы он был стабильным между запросами, при первом визите гостю
выдаётся подписанная cookie с UUID, а на последующих запросах она читается обратно.

Cookie подписана ``SECURITY__SECRET_KEY``, поэтому подставить чужой UUID вручную нельзя:
подделанная или просроченная cookie молча заменяется новой.

Middleware реализовано как чистый ASGI, без зависимости от ``starlette``.
"""

import uuid
from collections.abc import Awaitable, Callable, MutableMapping
from typing import Any, cast

from itsdangerous import BadSignature, URLSafeTimedSerializer

from sitepulse.core.config import Environment, Settings

type Scope = MutableMapping[str, Any]
type Message = MutableMapping[str, Any]
type Receive = Callable[[], Awaitable[Message]]
type Send = Callable[[Message], Awaitable[None]]
type ASGIApp = Callable[[Scope, Receive, Send], Awaitable[None]]

GUEST_COOKIE_NAME = "sitepulse_guest"
GUEST_STATE_KEY = "guest_id"

_COOKIE_SALT = "sitepulse.guest"


def _create_serializer(settings: Settings) -> URLSafeTimedSerializer:
    return URLSafeTimedSerializer(
        settings.security.secret_key.get_secret_value(),
        salt=_COOKIE_SALT,
    )


def _read_cookie(scope: Scope, name: str) -> str | None:
    headers = cast(list[tuple[bytes, bytes]], scope.get("headers", []))

    for header_name, header_value in headers:
        if header_name != b"cookie":
            continue

        for part in header_value.decode("latin-1").split(";"):
            cookie_name, separator, cookie_value = part.strip().partition("=")

            if separator and cookie_name == name:
                return cookie_value

    return None


def _load_guest_id(
    token: str | None,
    serializer: URLSafeTimedSerializer,
    max_age: int,
) -> uuid.UUID | None:
    """Возвращает UUID из cookie или ``None``, если cookie нет, она подделана или просрочена."""
    if token is None:
        return None

    try:
        payload = serializer.loads(token, max_age=max_age)
    except BadSignature:
        return None

    if not isinstance(payload, str):
        return None

    try:
        return uuid.UUID(payload)
    except ValueError:
        return None


def _build_set_cookie(
    token: str,
    max_age: int,
    *,
    secure: bool,
) -> bytes:
    parts = [
        f"{GUEST_COOKIE_NAME}={token}",
        f"Max-Age={max_age}",
        "Path=/",
        "HttpOnly",
        "SameSite=Lax",
    ]

    if secure:
        parts.append("Secure")

    return "; ".join(parts).encode("latin-1")


class GuestIdentityMiddleware:
    """Кладёт UUID гостя в ``request.state.guest_id`` и обновляет cookie в ответе.

    Cookie выдаётся при каждом ответе, поэтому срок жизни скользящий: гость, который
    заходит чаще, чем раз в ``guest_cookie_max_age``, сохраняет свой UUID.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        settings = cast(Settings, scope["app"].state.settings)
        max_age = settings.security.guest_cookie_max_age
        serializer = _create_serializer(settings)

        guest_id = _load_guest_id(
            _read_cookie(scope, GUEST_COOKIE_NAME),
            serializer,
            max_age,
        )

        if guest_id is None:
            guest_id = uuid.uuid4()

        scope.setdefault("state", {})[GUEST_STATE_KEY] = guest_id

        set_cookie = _build_set_cookie(
            serializer.dumps(str(guest_id)),
            max_age,
            secure=settings.app_environment is Environment.PRODUCTION,
        )

        async def send_with_cookie(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = [*message.get("headers", []), (b"set-cookie", set_cookie)]
                message = {**message, "headers": headers}

            await send(message)

        await self.app(scope, receive, send_with_cookie)
