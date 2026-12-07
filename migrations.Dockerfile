FROM python:3.14-slim

COPY --from=ghcr.io/astral-sh/uv:0.13.8 /uv /uvx /bin/

ENV PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PYTHONPATH=/app/src

WORKDIR /app

COPY pyproject.toml uv.lock ./

RUN uv sync --locked --no-dev --group migrations --no-install-project

COPY src/sitepulse ./src/sitepulse
COPY migrations ./migrations
COPY alembic.ini ./

CMD ["uv", "run", "--no-sync", "alembic", "upgrade", "head"]
