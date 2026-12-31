FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app
COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY dashboard ./dashboard
COPY simulator ./simulator
COPY alembic ./alembic
COPY alembic.ini ./alembic.ini
COPY client ./client
COPY examples ./examples

EXPOSE 8000 8001 8501
