FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN pip install --no-cache-dir "mcp==2.3.0"

COPY server.py .

EXPOSE 8000

CMD ["python", "server.py"]