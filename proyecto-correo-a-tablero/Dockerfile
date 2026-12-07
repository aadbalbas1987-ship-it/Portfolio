FROM python:3.13-slim
WORKDIR /app
RUN pip install --no-cache-dir "psycopg[binary]>=3.2,<4"
COPY src/ /app/src/
ENV NEXO_BIND=0.0.0.0
USER 10001
CMD ["python","src/server.py"]
