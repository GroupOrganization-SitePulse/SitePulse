from pydantic import TypeAdapter


class BaseRepository:
    @staticmethod
    def _validate[T](_type: type[T], values: object) -> T | None:
        return TypeAdapter(_type).validate_python(values) if values else None
