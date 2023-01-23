"""SNS alert notifier."""
import boto3
import json
from datetime import datetime
from typing import Dict, Optional
from ..config import settings


class SNSNotifier:
    """Send alerts via AWS SNS."""

    def __init__(self, topic_arn: Optional[str] = None):
        """
        Initialize SNS client.

        Args:
            topic_arn: SNS topic ARN (optional, uses config if not provided)
        """
        self.topic_arn = topic_arn or settings.sns_topic_arn
        self.client = boto3.client(
            'sns',
            region_name=settings.aws_region,
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key
        )

    def send_alert(
        self,
        stream_id: str,
        service: str,
        alert_type: str,
        message: str,
        metrics: Optional[Dict] = None
    ) -> bool:
        """
        Send alert to SNS topic.

        Args:
            stream_id: Stream identifier
            service: Service name (medialive, cloudfront)
            alert_type: Type of alert (bitrate_low, errors_high, etc)
            message: Alert message
            metrics: Optional metrics data

        Returns:
            True if alert sent successfully
        """
        if not self.topic_arn:
            print("SNS topic ARN not configured, skipping alert")
            return False

        subject = f"[{alert_type.upper()}] Stream Alert: {stream_id}"

        alert_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "stream_id": stream_id,
            "service": service,
            "alert_type": alert_type,
            "message": message,
            "metrics": metrics or {}
        }

        try:
            response = self.client.publish(
                TopicArn=self.topic_arn,
                Subject=subject,
                Message=json.dumps(alert_data, indent=2),
                MessageAttributes={
                    'service': {
                        'DataType': 'String',
                        'StringValue': service
                    },
                    'alert_type': {
                        'DataType': 'String',
                        'StringValue': alert_type
                    },
                    'severity': {
                        'DataType': 'String',
                        'StringValue': self._get_severity(alert_type)
                    }
                }
            )

            print(f"Alert sent: {response['MessageId']}")
            return True

        except Exception as e:
            print(f"Failed to send SNS alert: {e}")
            return False

    def _get_severity(self, alert_type: str) -> str:
        """Determine alert severity."""
        if 'critical' in alert_type.lower() or 'error' in alert_type.lower():
            return 'critical'
        elif 'warning' in alert_type.lower() or 'degraded' in alert_type.lower():
            return 'warning'
        else:
            return 'info'


class AlertRules:
    """Alert rules engine."""

    def __init__(self, notifier: SNSNotifier):
        """Initialize alert rules."""
        self.notifier = notifier

    def check_medialive_health(self, channel_id: str, metrics: Dict[str, float]) -> bool:
        """
        Check MediaLive channel health and send alerts if needed.

        Args:
            channel_id: Channel ID
            metrics: Current metrics

        Returns:
            True if healthy, False otherwise
        """
        alerts_sent = []

        # Check bitrate
        bitrate = metrics.get('input_bitrate', 0)
        if bitrate < settings.alert_threshold_bitrate:
            self.notifier.send_alert(
                stream_id=channel_id,
                service='medialive',
                alert_type='bitrate_low',
                message=f"Input bitrate below threshold: {bitrate} bps (threshold: {settings.alert_threshold_bitrate})",
                metrics=metrics
            )
            alerts_sent.append('bitrate_low')

        # Check errors
        errors = metrics.get('output_errors', 0)
        if errors > settings.alert_threshold_errors:
            self.notifier.send_alert(
                stream_id=channel_id,
                service='medialive',
                alert_type='errors_high',
                message=f"Output errors above threshold: {errors} (threshold: {settings.alert_threshold_errors})",
                metrics=metrics
            )
            alerts_sent.append('errors_high')

        return len(alerts_sent) == 0

    def check_cloudfront_health(self, distribution_id: str, metrics: Dict[str, float]) -> bool:
        """
        Check CloudFront health and send alerts if needed.

        Args:
            distribution_id: Distribution ID
            metrics: Current metrics

        Returns:
            True if healthy, False otherwise
        """
        error_rate = metrics.get('error_rate', 0)

        # Alert if error rate > 5%
        if error_rate > 5.0:
            self.notifier.send_alert(
                stream_id=distribution_id,
                service='cloudfront',
                alert_type='error_rate_high',
                message=f"Error rate above 5%: {error_rate:.2f}%",
                metrics=metrics
            )
            return False

        return True
