# Stream Health Monitor

Python-based monitoring tool for AWS video streaming infrastructure. Monitors MediaLive channels and CloudFront distributions, collects CloudWatch metrics, exports to Prometheus, and sends SNS alerts when streams degrade.

## Features

- ✅ Monitor AWS MediaLive channels (bitrate, errors)
- ✅ Monitor CloudFront distributions (requests, error rates)
- ✅ Collect CloudWatch metrics with configurable intervals
- ✅ Prometheus metrics exporter
- ✅ SNS alerting with threshold-based rules
- ✅ Grafana dashboards for visualization
- ✅ Docker + docker-compose for easy deployment
- ✅ GitLab CI pipeline (test, build, deploy)

## Tech Stack

- **Python 3.11** - Application runtime
- **FastAPI** - REST API framework
- **boto3** - AWS SDK for Python
- **prometheus_client** - Metrics export
- **Prometheus** - Metrics storage
- **Grafana** - Visualization
- **Docker** - Containerization

## Architecture

```
┌──────────────────────────────────────┐
│   AWS Streaming Infrastructure       │
│  - MediaLive Channels                │
│  - CloudFront Distributions          │
└───────────────┬──────────────────────┘
                │ CloudWatch Metrics
                ▼
┌──────────────────────────────────────┐
│  Stream Health Monitor (FastAPI)     │
│  - Metrics Collector                 │
│  - Alert Rules Engine                │
│  - Prometheus Exporter               │
└─────┬─────────────────┬──────────────┘
      │                 │
      ▼                 ▼
┌─────────────┐   ┌───────────┐
│ Prometheus  │   │ SNS Alerts│
└──────┬──────┘   └───────────┘
       │
       ▼
┌─────────────┐
│  Grafana    │
└─────────────┘
```

## Quick Start

### Local Development

```bash
# 1. Clone repository
git clone <repo-url>
cd stream-health-monitor

# 2. Copy environment template
cp .env.example .env

# 3. Configure AWS credentials in .env
# Edit .env and add your AWS credentials and SNS topic ARN

# 4. Start all services with Docker Compose
docker-compose up -d

# 5. Access services
# - API: http://localhost:8000
# - API Docs: http://localhost:8000/docs
# - Prometheus: http://localhost:9091
# - Grafana: http://localhost:3000 (admin/admin)
```

### Without Docker

```bash
# Install Python dependencies
pip install -r requirements.txt

# Export AWS credentials
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
export AWS_REGION=eu-central-1
export SNS_TOPIC_ARN=arn:aws:sns:...

# Run application
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000
```

## API Endpoints

### Health & Metrics

- `GET /health` - Health check with monitoring stats
- `GET /metrics` - Prometheus metrics endpoint

### Stream Management

- `GET /api/streams` - List all monitored streams
- `POST /api/streams/medialive/{channel_id}` - Add MediaLive channel
- `POST /api/streams/cloudfront/{distribution_id}` - Add CloudFront distribution
- `GET /api/streams/{stream_id}/status` - Get real-time stream health

### Example: Add Stream to Monitoring

```bash
# Add MediaLive channel
curl -X POST http://localhost:8000/api/streams/medialive/my-channel-123

# Add CloudFront distribution
curl -X POST http://localhost:8000/api/streams/cloudfront/E1234ABCD5678

# Check stream status
curl http://localhost:8000/api/streams/my-channel-123/status
```

## Configuration

Environment variables (see `.env.example`):

| Variable | Description | Default |
|----------|-------------|---------|
| `AWS_REGION` | AWS region | `eu-central-1` |
| `AWS_ACCESS_KEY_ID` | AWS access key | - |
| `AWS_SECRET_ACCESS_KEY` | AWS secret key | - |
| `SNS_TOPIC_ARN` | SNS topic for alerts | - |
| `PORT` | API port | `8000` |
| `CHECK_INTERVAL` | Monitoring interval (seconds) | `60` |
| `ALERT_THRESHOLD_BITRATE` | Min bitrate threshold (bps) | `1000000` |
| `ALERT_THRESHOLD_ERRORS` | Max error count threshold | `10` |

## Grafana Dashboard

1. Access Grafana at http://localhost:3000
2. Login with `admin` / `admin`
3. Go to **Dashboards** → **Import**
4. Upload `dashboards/stream-health.json`
5. Dashboard shows:
   - Stream bitrate over time
   - Error rates
   - CloudFront requests
   - Health status (green/red)

## Alerts

SNS alerts are sent when:
- **MediaLive**: Input bitrate < 1 Mbps OR output errors > 10
- **CloudFront**: Error rate > 5%

Alert messages include:
- Timestamp
- Stream ID
- Service (medialive/cloudfront)
- Alert type
- Current metrics
- Severity (info/warning/critical)

## Development

### Run Tests

```bash
# Install dev dependencies
pip install pytest pytest-cov flake8 black

# Run tests with coverage
pytest tests/ --cov=src --cov-report=term-missing

# Code quality
flake8 src/
black --check src/
```

### GitLab CI Pipeline

Pipeline stages:
1. **Test**: Lint (flake8, black) + pytest with coverage
2. **Build**: Docker image build and push
3. **Deploy**: Staging (manual), Production (manual, tags only)

## Metrics Collected

### MediaLive Metrics

- `stream_input_bitrate_bps` - Input bitrate
- `stream_output_errors_total` - Output errors counter
- `stream_health_status` - Health status (1=healthy, 0=unhealthy)

### CloudFront Metrics

- `cloudfront_requests_total` - Total requests
- `cloudfront_error_rate_percent` - 4xx + 5xx error rate
- `stream_health_status` - Health status

## Production Deployment

For production AWS deployment:

1. Create ECS cluster
2. Configure ECR repository
3. Update `.gitlab-ci.yml` deploy stages with ECS deployment commands
4. Set GitLab CI/CD variables for AWS credentials
5. Tag release: `git tag v1.0.0 && git push --tags`

## License

MIT

## Author

Built for monitoring production AWS streaming infrastructure.
