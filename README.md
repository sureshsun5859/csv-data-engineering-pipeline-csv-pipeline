# CSV Data Engineering Pipeline

A small, standalone Python example that reads a CSV, validates and normalizes
rows, and writes processed and rejected CSV files.

## Run locally

```powershell
cd D:\sures\Documents\GitHub\csv-data-engineering-pipeline
python pipeline.py
```

Outputs:

- `data/output/processed_orders.csv`
- `data/output/rejected_orders.csv`

Custom paths:

```powershell
python pipeline.py --input data\input\orders.csv --output data\output\processed_orders.csv --rejected data\output\rejected_orders.csv
```

Tests:

```powershell
python -m unittest discover -s tests -p "test_*.py"
```

## Docker

Build and run:

```powershell
docker build -t csv-pipeline .
docker run --rm `
  -v "${PWD}\data\input:/data/input:ro" `
  -v "${PWD}\data\output:/data/output" `
  csv-pipeline
```

Or:

```powershell
docker compose up --build
```

The container runs as a non-root user and uses bind-mounted input/output
directories.

## Deployment options

### Azure Container Apps Jobs

Build and push to Azure Container Registry, create a Container Apps Job, mount
Azure Blob or Azure Files storage at `/data/input` and `/data/output`, and
configure a schedule or event trigger.

### AWS ECS or AWS Batch

Push the image to Amazon ECR. Add the image to an ECS task or Batch job, mount
shared storage or pass a workflow-specific input location, and run on a schedule.

### Kubernetes

Deploy as a `Job` or `CronJob`. Use a `PersistentVolumeClaim` or object-store
integration for input and output. Do not place secrets in the image or CSV files.

For production, replace polling with a message or schedule trigger and route
rejected rows to a dedicated data-quality store.
