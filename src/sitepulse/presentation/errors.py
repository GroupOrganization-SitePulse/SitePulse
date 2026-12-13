from fastapi import HTTPException
from pydantic import ValidationError

HTTP_422_UNPROCESSABLE = 422


def validation_error_to_http(error: ValidationError) -> HTTPException:
    """Превращает ошибку валидации схемы в ответ 422 в том же формате, что у FastAPI."""
    detail = [
        {
            "loc": ["body", *(str(part) for part in item["loc"])],
            "msg": item["msg"],
            "type": item["type"],
        }
        for item in error.errors(include_url=False, include_context=False, include_input=False)
    ]

    return HTTPException(status_code=HTTP_422_UNPROCESSABLE, detail=detail)
