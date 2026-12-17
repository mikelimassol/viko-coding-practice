# Build context is the repo root; .dockerignore trims it.
FROM node:26.15.0-trixie-slim AS frontend-build
WORKDIR /build/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM ghcr.io/astral-sh/uv:0.13.10-python3.14-trixie-slim
RUN useradd --system --no-create-home --uid 10001 app
WORKDIR /app/backend
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --locked --no-dev
COPY backend/ ./
COPY exercises/ /app/exercises/
COPY --from=frontend-build /build/frontend/out /app/frontend/out
ENV PATH="/app/backend/.venv/bin:$PATH"
USER app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --start-interval=1s --retries=3 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=4)"]
ENTRYPOINT ["./entrypoint.sh"]
