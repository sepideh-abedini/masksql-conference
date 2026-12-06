FROM python:3.12-slim-bookworm

RUN pip install --no-cache-dir uv

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project --no-install-package booktype

COPY configs configs
COPY src src
COPY main-batch.py ./

ENV PATH="/app/.venv/bin:$PATH"

ENTRYPOINT ["python", "main-batch.py"]
CMD ["-c", "configs/full.yaml"]
