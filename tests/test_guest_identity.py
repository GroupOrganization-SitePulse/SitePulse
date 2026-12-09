import asyncio
import uuid
from collections.abc import Awaitable, Callable
from types import SimpleNamespace
from typing import Any, override

from itsdangerous import TimestampSigner, URLSafeTimedSerializer
from pydantic import SecretStr

from sitepulse.core.config import DatabaseSettings, Environment, SecuritySettings, Settings
from sitepulse.presentation.guest_identity import (
    GUEST_COOKIE_NAME,
    GUEST_STATE_KEY,
    GuestIdentityMiddleware,
)

SECRET = "test-secret-key-for-guest-cookies"
SALT = "sitepulse.guest"

type Scope = dict[str, Any]
type Message = dict[str, Any]


def make_settings(
    *,
    secret: str = SECRET,
    environment: Environment = Environment.DEVELOPMENT,
) -> Settings:
    return Settings(
        app_environment=environment,
        security=SecuritySettings(secret_key=SecretStr(secret)),
        database=DatabaseSettings(url="postgresql+asyncpg://user:password@localhost/db"),
    )


def sign(value: str, *, secret: str = SECRET) -> str:
    return URLSafeTimedSerializer(secret, salt=SALT).dumps(value)


class AgedSigner(TimestampSigner):
    """Подписывает так, будто токен выдан давно."""

    @override
    def get_timestamp(self) -> int:
        return super().get_timestamp() - 10 * 365 * 24 * 3600


def run_request(
    settings: Settings,
    cookie_header: str | None = None,
    scope_type: str = "http",
) -> tuple[Scope, list[tuple[bytes, bytes]]]:
    """Прогоняет один запрос через middleware и возвращает scope и заголовки ответа."""
    seen_scope: Scope = {}

    async def inner_app(
        scope: Scope,
        receive: Callable[[], Awaitable[Message]],
        send: Callable[[Message], Awaitable[None]],
    ) -> None:
        seen_scope.update(scope)

        if scope["type"] == "http":
            await send(
                {
                    "type": "http.response.start",
                    "status": 200,
                    "headers": [(b"content-type", b"text/plain")],
                },
            )
            await send({"type": "http.response.body", "body": b"ok"})

    async def receive() -> Message:
        return {"type": "http.request", "body": b"", "more_body": False}

    sent: list[Message] = []

    async def send(message: Message) -> None:
        sent.append(message)

    headers = [] if cookie_header is None else [(b"cookie", cookie_header.encode("latin-1"))]
    scope: Scope = {
        "type": scope_type,
        "headers": headers,
        "app": SimpleNamespace(state=SimpleNamespace(settings=settings)),
    }

    asyncio.run(GuestIdentityMiddleware(inner_app)(scope, receive, send))

    start = next((m for m in sent if m["type"] == "http.response.start"), None)
    response_headers = [] if start is None else list(start["headers"])

    return seen_scope, response_headers


def get_set_cookie(headers: list[tuple[bytes, bytes]]) -> str:
    values = [value.decode("latin-1") for name, value in headers if name == b"set-cookie"]
    assert len(values) == 1
    return values[0]


def cookie_token(set_cookie: str) -> str:
    first_part = set_cookie.split(";")[0]
    name, _, token = first_part.partition("=")
    assert name == GUEST_COOKIE_NAME
    return token


def cookie_guest_id(set_cookie: str, *, secret: str = SECRET) -> uuid.UUID:
    payload = URLSafeTimedSerializer(secret, salt=SALT).loads(cookie_token(set_cookie))
    return uuid.UUID(payload)


def test_new_visitor_gets_guest_id_and_cookie() -> None:
    scope, headers = run_request(make_settings())

    guest_id = scope["state"][GUEST_STATE_KEY]
    assert isinstance(guest_id, uuid.UUID)
    assert cookie_guest_id(get_set_cookie(headers)) == guest_id


def test_cookie_attributes() -> None:
    settings = make_settings()
    _, headers = run_request(settings)
    set_cookie = get_set_cookie(headers)

    assert f"Max-Age={settings.security.guest_cookie_max_age}" in set_cookie
    assert "Path=/" in set_cookie
    assert "HttpOnly" in set_cookie
    assert "SameSite=Lax" in set_cookie
    assert "Secure" not in set_cookie


def test_cookie_is_secure_in_production() -> None:
    _, headers = run_request(make_settings(environment=Environment.PRODUCTION))

    assert "Secure" in get_set_cookie(headers)


def test_returning_visitor_keeps_guest_id() -> None:
    original = uuid.uuid4()
    cookie = f"{GUEST_COOKIE_NAME}={sign(str(original))}"

    scope, headers = run_request(make_settings(), cookie)

    assert scope["state"][GUEST_STATE_KEY] == original
    assert cookie_guest_id(get_set_cookie(headers)) == original


def test_guest_id_is_found_among_other_cookies() -> None:
    original = uuid.uuid4()
    cookie = f"theme=dark; {GUEST_COOKIE_NAME}={sign(str(original))}; lang=ru"

    scope, _ = run_request(make_settings(), cookie)

    assert scope["state"][GUEST_STATE_KEY] == original


def test_different_visitors_get_different_ids() -> None:
    first, _ = run_request(make_settings())
    second, _ = run_request(make_settings())

    assert first["state"][GUEST_STATE_KEY] != second["state"][GUEST_STATE_KEY]


def test_tampered_cookie_is_replaced() -> None:
    original = uuid.uuid4()
    token = sign(str(original))
    tampered = token[:-1] + ("A" if token[-1] != "A" else "B")

    scope, headers = run_request(make_settings(), f"{GUEST_COOKIE_NAME}={tampered}")

    assert scope["state"][GUEST_STATE_KEY] != original
    assert cookie_guest_id(get_set_cookie(headers)) == scope["state"][GUEST_STATE_KEY]


def test_plain_uuid_without_signature_is_rejected() -> None:
    forged = uuid.uuid4()

    scope, _ = run_request(make_settings(), f"{GUEST_COOKIE_NAME}={forged}")

    assert scope["state"][GUEST_STATE_KEY] != forged


def test_cookie_signed_with_other_secret_is_rejected() -> None:
    original = uuid.uuid4()
    cookie = f"{GUEST_COOKIE_NAME}={sign(str(original), secret='another-secret')}"

    scope, _ = run_request(make_settings(), cookie)

    assert scope["state"][GUEST_STATE_KEY] != original


def test_signed_non_uuid_payload_is_rejected() -> None:
    cookie = f"{GUEST_COOKIE_NAME}={sign('not-a-uuid')}"

    scope, _ = run_request(make_settings(), cookie)

    assert isinstance(scope["state"][GUEST_STATE_KEY], uuid.UUID)


def test_expired_cookie_is_replaced() -> None:
    original = uuid.uuid4()
    token = URLSafeTimedSerializer(SECRET, salt=SALT, signer=AgedSigner).dumps(str(original))

    scope, _ = run_request(make_settings(), f"{GUEST_COOKIE_NAME}={token}")

    assert scope["state"][GUEST_STATE_KEY] != original


def test_garbage_cookie_header_does_not_crash() -> None:
    scope, _ = run_request(make_settings(), "===; ;;; sitepulse_guest; \x00broken")

    assert isinstance(scope["state"][GUEST_STATE_KEY], uuid.UUID)


def test_non_http_scope_is_passed_through() -> None:
    scope, headers = run_request(make_settings(), scope_type="lifespan")

    assert "state" not in scope
    assert headers == []
