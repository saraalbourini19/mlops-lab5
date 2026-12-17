FROM python:3.11-slim
WORKDIR /app
RUN pip install --no-cache-dir prometheus-client
COPY server.py .
USER 10001
EXPOSE 8000
CMD ["python", "server.py"]
