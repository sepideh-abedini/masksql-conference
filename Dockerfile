FROM python:3.12.16-slim-bookworm

RUN pip install --no-cache-dir uv==0.12.3

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project

COPY src src
COPY cli.py ./

ENV PATH="/app/.venv/bin:$PATH"

ENTRYPOINT ["python", "cli.py"]
CMD ["--help"]
