FROM python:3.14-slim
COPY --from=astral/uv:0.11 /uv /bin/uv
WORKDIR /srv

# Packages first: this layer is rebuilt only when the lock file changes
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev

# Then the code, which changes every day
COPY . .

ENV PATH="/srv/.venv/bin:$PATH"
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]