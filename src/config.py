"""Configuration management."""
import os
from typing import List
from pydantic import BaseSettings


class Settings(BaseSettings):
    """Application settings."""

    # AWS Configuration
    aws_region: str = os.getenv("AWS_REGION", "eu-central-1")
    aws_access_key_id: str = os.getenv("AWS_ACCESS_KEY_ID", "")
    aws_secret_access_key: str = os.getenv("AWS_SECRET_ACCESS_KEY", "")

    # Application
    app_name: str = "stream-health-monitor"
    app_version: str = "1.0.0"
    port: int = int(os.getenv("PORT", "8000"))

    # Monitoring
    check_interval: int = 60  # seconds
    alert_threshold_bitrate: int = 1000000  # 1 Mbps
    alert_threshold_errors: int = 10

    # SNS Alerts
    sns_topic_arn: str = os.getenv("SNS_TOPIC_ARN", "")

    # Prometheus
    metrics_port: int = int(os.getenv("METRICS_PORT", "9090"))

    class Config:
        env_file = ".env"


settings = Settings()
