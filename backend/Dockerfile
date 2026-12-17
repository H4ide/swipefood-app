# Server
FROM python:3.14-slim AS backend
WORKDIR /src
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Tests
FROM backend AS backend-test
COPY requirements-dev.txt ./
RUN pip install --no-cache-dir -r requirements-dev.txt
