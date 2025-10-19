FROM ghcr.io/astral-sh/uv:python3.12-trixie-slim
WORKDIR /app
RUN --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --frozen --compile-bytecode
COPY app/ ./app
EXPOSE 8000
CMD ["uv", "run", "ddtrace-run", "fastapi", "dev", "--host", "0.0.0.0"]
