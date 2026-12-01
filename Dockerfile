FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /opt/payguard
COPY . .
RUN python -m pip install --no-cache-dir -r requirements.txt . \
    && useradd --create-home payguard \
    && mkdir -p /opt/payguard/data \
    && chown -R payguard:payguard /opt/payguard/data
USER payguard
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
