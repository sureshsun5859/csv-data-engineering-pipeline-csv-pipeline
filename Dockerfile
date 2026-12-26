FROM python:3.12-slim

WORKDIR /app

COPY pipeline.py /app/pipeline.py

RUN useradd --create-home --uid 10001 pipeline && \
    mkdir -p /data/input /data/output && \
    chown -R pipeline:pipeline /data

USER pipeline

ENTRYPOINT ["python", "/app/pipeline.py"]
CMD ["--input", "/data/input/orders.csv", "--output", "/data/output/processed_orders.csv", "--rejected", "/data/output/rejected_orders.csv"]
