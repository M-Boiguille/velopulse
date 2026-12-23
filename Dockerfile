FROM python:3.12-slim
WORKDIR /app
COPY app/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
RUN adduser --disabled-password --gecos "" appuser && \
  chown -R appuser:appuser /app
USER appuser
EXPOSE 8000
HEALTHCHECK --start-period=5s --interval=1m --timeout=30s --retries=3 \
  CMD python -c "import urllib.request; r = urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=2)" || exit 1
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
