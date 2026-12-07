class ModeratorAlreadyExistsError(Exception):
    """Модератор с таким именем пользователя уже существует."""


class InvalidModeratorCredentialsError(Exception):
    """Неверное имя пользователя или пароль."""
