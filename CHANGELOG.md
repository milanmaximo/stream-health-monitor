# Changelog

All notable changes to Stream Health Monitor will be documented in this file.

## [1.0.0] - 2023-02-06

### Added
- Initial release
- CloudWatch metrics collector for MediaLive and CloudFront
- Prometheus metrics exporter
- SNS alert notifications with threshold-based rules
- FastAPI REST API for stream management
- Docker and docker-compose setup
- GitLab CI/CD pipeline (test, build, deploy)
- Grafana dashboard for visualization
- Comprehensive test suite with pytest
- Environment-based configuration

### Features
- Monitor AWS MediaLive channels (bitrate, output errors)
- Monitor CloudFront distributions (requests, error rates)
- Background task for periodic metric collection (60s interval)
- Automatic health status determination
- SNS alerts on threshold violations
- Prometheus metrics endpoint
- Grafana dashboard import

### Infrastructure
- Python 3.11 with FastAPI
- boto3 for AWS SDK
- Prometheus + Grafana stack
- GitLab CI with test/build/deploy stages
- Docker multi-stage builds

## [Unreleased]

### Planned
- Database persistence for monitored streams
- Historical metrics storage
- Multi-region support
- Custom alert rules API
- Webhook notifications
