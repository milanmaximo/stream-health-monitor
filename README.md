# Stream Health Monitor

Python-based monitoring tool for AWS video streaming infrastructure.

## Features

- Monitor AWS MediaLive, MediaPackage, CloudFront streams
- Collect CloudWatch metrics (bitrate, buffering, errors)
- Prometheus exporter
- SNS alerting
- Grafana dashboards

## Tech Stack

- Python 3.11
- FastAPI
- boto3 (AWS SDK)
- prometheus_client
- Docker + docker-compose

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Configure AWS credentials
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
export AWS_REGION=eu-central-1

# Run locally
python src/main.py

# Or with Docker
docker-compose up
```

## Endpoints

- `GET /health` - Health check
- `GET /metrics` - Prometheus metrics
- `GET /api/streams` - List monitored streams
- `GET /api/streams/{id}/status` - Stream health status

## Grafana Dashboard

Import `dashboards/stream-health.json` to visualize stream metrics.

## Development

Built for monitoring production AWS streaming infrastructure.
