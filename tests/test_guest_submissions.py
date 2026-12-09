import asyncio
import uuid
from collections.abc import Coroutine
from typing import Any

from fastapi import HTTPException
from pydantic import AnyHttpUrl, SecretStr

from sitepulse.composition import MockServicesContainer
from sitepulse.core.config import DatabaseSettings, SecuritySettings, Settings
from sitepulse.modules.complaints.enums import ComplaintCategory
from sitepulse.modules.websites.schemas import WebsiteCreate
from sitepulse.presentation.routers.comments import CommentRequest, create_comment
from sitepulse.presentation.routers.complaints import ComplaintRequest, create_complaint

UNKNOWN_WEBSITE_ID = 999


def make_container() -> MockServicesContainer:
    settings = Settings(
        security=SecuritySettings(secret_key=SecretStr("test-secret-key-for-guest-cookies")),
        database=DatabaseSettings(url="postgresql+asyncpg://user:password@localhost/db"),
    )

    return MockServicesContainer(settings)


def create_website(container: MockServicesContainer) -> int:
    website = asyncio.run(
        container.websites.create(
            WebsiteCreate(name="Example", url=AnyHttpUrl("https://example.com")),
        ),
    )

    return website.id


def expect_http_error(coroutine: Coroutine[Any, Any, object]) -> HTTPException:
    try:
        asyncio.run(coroutine)
    except HTTPException as error:
        return error

    raise AssertionError("Ожидался HTTPException, но он не был выброшен.")


def test_comment_author_is_guest_id() -> None:
    container = make_container()
    website_id = create_website(container)
    guest_id = uuid.uuid4()

    comment = asyncio.run(
        create_comment(website_id, CommentRequest(content="Отличный сайт"), guest_id, container),
    )

    assert comment.author_id == guest_id
    assert comment.website_id == website_id
    assert comment.content == "Отличный сайт"


def test_comment_is_stored_through_service() -> None:
    container = make_container()
    website_id = create_website(container)

    comment = asyncio.run(
        create_comment(website_id, CommentRequest(content="Привет"), uuid.uuid4(), container),
    )

    assert asyncio.run(container.comments.get_by_id(comment.id)) == comment


def test_same_guest_keeps_author_id_across_comments() -> None:
    container = make_container()
    website_id = create_website(container)
    guest_id = uuid.uuid4()

    first = asyncio.run(
        create_comment(website_id, CommentRequest(content="Первый"), guest_id, container),
    )
    second = asyncio.run(
        create_comment(website_id, CommentRequest(content="Второй"), guest_id, container),
    )
    other = asyncio.run(
        create_comment(website_id, CommentRequest(content="Чужой"), uuid.uuid4(), container),
    )

    assert first.author_id == second.author_id == guest_id
    assert other.author_id != guest_id


def test_comment_content_is_stripped() -> None:
    container = make_container()
    website_id = create_website(container)

    comment = asyncio.run(
        create_comment(website_id, CommentRequest(content="  текст  "), uuid.uuid4(), container),
    )

    assert comment.content == "текст"


def test_empty_comment_is_rejected_with_422() -> None:
    container = make_container()
    website_id = create_website(container)

    error = expect_http_error(
        create_comment(website_id, CommentRequest(content="   "), uuid.uuid4(), container),
    )

    detail: Any = error.detail

    assert error.status_code == 422
    assert detail[0]["loc"] == ["body", "content"]


def test_too_long_comment_is_rejected_with_422() -> None:
    container = make_container()
    website_id = create_website(container)

    error = expect_http_error(
        create_comment(website_id, CommentRequest(content="а" * 5001), uuid.uuid4(), container),
    )

    assert error.status_code == 422


def test_comment_for_unknown_website_returns_404() -> None:
    container = make_container()

    error = expect_http_error(
        create_comment(
            UNKNOWN_WEBSITE_ID,
            CommentRequest(content="Привет"),
            uuid.uuid4(),
            container,
        ),
    )

    assert error.status_code == 404


def test_complaint_author_is_guest_id() -> None:
    container = make_container()
    website_id = create_website(container)
    guest_id = uuid.uuid4()

    complaint = asyncio.run(
        create_complaint(
            website_id,
            ComplaintRequest(category=ComplaintCategory.SCAM, content="Мошенничество"),
            guest_id,
            container,
        ),
    )

    assert complaint.author_id == guest_id
    assert complaint.website_id == website_id
    assert complaint.category is ComplaintCategory.SCAM
    assert complaint.content == "Мошенничество"


def test_complaint_is_stored_through_service() -> None:
    container = make_container()
    website_id = create_website(container)

    complaint = asyncio.run(
        create_complaint(
            website_id,
            ComplaintRequest(category=ComplaintCategory.OTHER, content="Жалоба"),
            uuid.uuid4(),
            container,
        ),
    )

    assert asyncio.run(container.complaints.get_by_id(complaint.id)) == complaint


def test_empty_complaint_is_rejected_with_422() -> None:
    container = make_container()
    website_id = create_website(container)

    error = expect_http_error(
        create_complaint(
            website_id,
            ComplaintRequest(category=ComplaintCategory.FRAUD, content=""),
            uuid.uuid4(),
            container,
        ),
    )

    detail: Any = error.detail

    assert error.status_code == 422
    assert detail[0]["loc"] == ["body", "content"]


def test_complaint_for_unknown_website_returns_404() -> None:
    container = make_container()

    error = expect_http_error(
        create_complaint(
            UNKNOWN_WEBSITE_ID,
            ComplaintRequest(category=ComplaintCategory.OTHER, content="Жалоба"),
            uuid.uuid4(),
            container,
        ),
    )

    assert error.status_code == 404
