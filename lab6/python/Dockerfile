# Stage 1: build the virtualenv with uv
FROM python:3.12-slim AS build
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

# Stage 2: lean runtime without uv or build tools
FROM python:3.12-slim AS final
WORKDIR /app
COPY --from=build /app/.venv .venv
COPY payments payments
ENV PATH="/app/.venv/bin:$PATH"
USER 1000
EXPOSE 8080
CMD ["uvicorn", "payments.main:app", "--host", "0.0.0.0", "--port", "8080"]
