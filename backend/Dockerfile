# Python + packages. Rebuilt only when requirements change; code and data are mounted.
FROM python:3.14-slim
WORKDIR /src
COPY requirements.txt requirements-dev.txt ./
RUN pip install --no-cache-dir -r requirements.txt -r requirements-dev.txt
