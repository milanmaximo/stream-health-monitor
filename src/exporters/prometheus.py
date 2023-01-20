"""Prometheus metrics exporter."""
from prometheus_client import Gauge, Counter, Info
from typing import Dict

# Define metrics
stream_bitrate = Gauge(
    'stream_input_bitrate_bps',
    'Stream input bitrate in bits per second',
    ['channel_id', 'pipeline']
)

stream_errors = Counter(
    'stream_output_errors_total',
    'Total number of stream output errors',
    ['channel_id', 'pipeline']
)

cloudfront_requests = Gauge(
    'cloudfront_requests_total',
    'Total CloudFront requests',
    ['distribution_id']
)

cloudfront_error_rate = Gauge(
    'cloudfront_error_rate_percent',
    'CloudFront error rate (4xx + 5xx)',
    ['distribution_id']
)

stream_health = Gauge(
    'stream_health_status',
    'Stream health status (1=healthy, 0=unhealthy)',
    ['stream_id', 'service']
)

collector_info = Info(
    'stream_monitor_collector',
    'Stream monitor collector information'
)


class PrometheusExporter:
    """Export stream metrics to Prometheus."""

    def __init__(self):
        """Initialize exporter."""
        collector_info.info({
            'version': '1.0.0',
            'service': 'stream-health-monitor'
        })

    def update_medialive_metrics(self, channel_id: str, metrics: Dict[str, float]):
        """
        Update MediaLive metrics.

        Args:
            channel_id: MediaLive channel ID
            metrics: Dictionary with metric values
        """
        if 'input_bitrate' in metrics:
            stream_bitrate.labels(
                channel_id=channel_id,
                pipeline='0'
            ).set(metrics['input_bitrate'])

        if 'output_errors' in metrics:
            stream_errors.labels(
                channel_id=channel_id,
                pipeline='0'
            ).inc(metrics['output_errors'])

        # Determine health based on thresholds
        is_healthy = (
            metrics.get('input_bitrate', 0) > 500000 and  # > 500 Kbps
            metrics.get('output_errors', 0) < 5
        )

        stream_health.labels(
            stream_id=channel_id,
            service='medialive'
        ).set(1 if is_healthy else 0)

    def update_cloudfront_metrics(self, distribution_id: str, metrics: Dict[str, float]):
        """
        Update CloudFront metrics.

        Args:
            distribution_id: CloudFront distribution ID
            metrics: Dictionary with metric values
        """
        if 'requests' in metrics:
            cloudfront_requests.labels(
                distribution_id=distribution_id
            ).set(metrics['requests'])

        if 'error_rate' in metrics:
            cloudfront_error_rate.labels(
                distribution_id=distribution_id
            ).set(metrics['error_rate'])

        # Determine health based on error rate
        is_healthy = metrics.get('error_rate', 100) < 5.0  # < 5% error rate

        stream_health.labels(
            stream_id=distribution_id,
            service='cloudfront'
        ).set(1 if is_healthy else 0)
