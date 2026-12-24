FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=8080
WORKDIR /srv/backend
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home --uid 10001 rescue
COPY backend/ .
USER rescue
CMD ["sh","-c","exec uvicorn app.main:app --host 0.0.0.0 --port \"$PORT\" --no-access-log --no-proxy-headers"]
