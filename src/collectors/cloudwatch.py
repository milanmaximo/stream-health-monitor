"""CloudWatch metrics collector for AWS streaming services."""
import boto3
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from ..config import settings


class CloudWatchCollector:
    """Collect metrics from AWS CloudWatch."""

    def __init__(self):
        """Initialize CloudWatch client."""
        self.client = boto3.client(
            'cloudwatch',
            region_name=settings.aws_region,
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key
        )

    def get_medialive_metrics(
        self,
        channel_id: str,
        period: int = 300,
        duration_minutes: int = 5
    ) -> Dict[str, float]:
        """
        Get MediaLive channel metrics.

        Args:
            channel_id: MediaLive channel ID
            period: Metric period in seconds (default 5min)
            duration_minutes: How far back to look (default 5min)

        Returns:
            Dictionary with metric values
        """
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(minutes=duration_minutes)

        metrics = {}

        # Input video bitrate
        try:
            response = self.client.get_metric_statistics(
                Namespace='AWS/MediaLive',
                MetricName='InputVideoBitrate',
                Dimensions=[
                    {'Name': 'ChannelId', 'Value': channel_id},
                    {'Name': 'Pipeline', 'Value': '0'}
                ],
                StartTime=start_time,
                EndTime=end_time,
                Period=period,
                Statistics=['Average']
            )

            if response['Datapoints']:
                latest = sorted(response['Datapoints'], key=lambda x: x['Timestamp'])[-1]
                metrics['input_bitrate'] = latest['Average']
        except Exception as e:
            print(f"Error fetching input bitrate for {channel_id}: {e}")
            metrics['input_bitrate'] = 0

        # Output errors
        try:
            response = self.client.get_metric_statistics(
                Namespace='AWS/MediaLive',
                MetricName='OutputErrors',
                Dimensions=[
                    {'Name': 'ChannelId', 'Value': channel_id},
                    {'Name': 'Pipeline', 'Value': '0'}
                ],
                StartTime=start_time,
                EndTime=end_time,
                Period=period,
                Statistics=['Sum']
            )

            if response['Datapoints']:
                latest = sorted(response['Datapoints'], key=lambda x: x['Timestamp'])[-1]
                metrics['output_errors'] = latest['Sum']
        except Exception as e:
            print(f"Error fetching output errors for {channel_id}: {e}")
            metrics['output_errors'] = 0

        return metrics

    def get_cloudfront_metrics(
        self,
        distribution_id: str,
        period: int = 300,
        duration_minutes: int = 5
    ) -> Dict[str, float]:
        """
        Get CloudFront distribution metrics.

        Args:
            distribution_id: CloudFront distribution ID
            period: Metric period in seconds
            duration_minutes: How far back to look

        Returns:
            Dictionary with metric values
        """
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(minutes=duration_minutes)

        metrics = {}

        # Requests
        try:
            response = self.client.get_metric_statistics(
                Namespace='AWS/CloudFront',
                MetricName='Requests',
                Dimensions=[
                    {'Name': 'DistributionId', 'Value': distribution_id}
                ],
                StartTime=start_time,
                EndTime=end_time,
                Period=period,
                Statistics=['Sum']
            )

            if response['Datapoints']:
                latest = sorted(response['Datapoints'], key=lambda x: x['Timestamp'])[-1]
                metrics['requests'] = latest['Sum']
        except Exception as e:
            print(f"Error fetching requests: {e}")
            metrics['requests'] = 0

        # Error rate (4xx + 5xx)
        try:
            response_4xx = self.client.get_metric_statistics(
                Namespace='AWS/CloudFront',
                MetricName='4xxErrorRate',
                Dimensions=[
                    {'Name': 'DistributionId', 'Value': distribution_id}
                ],
                StartTime=start_time,
                EndTime=end_time,
                Period=period,
                Statistics=['Average']
            )

            response_5xx = self.client.get_metric_statistics(
                Namespace='AWS/CloudFront',
                MetricName='5xxErrorRate',
                Dimensions=[
                    {'Name': 'DistributionId', 'Value': distribution_id}
                ],
                StartTime=start_time,
                EndTime=end_time,
                Period=period,
                Statistics=['Average']
            )

            error_4xx = 0
            error_5xx = 0

            if response_4xx['Datapoints']:
                latest = sorted(response_4xx['Datapoints'], key=lambda x: x['Timestamp'])[-1]
                error_4xx = latest['Average']

            if response_5xx['Datapoints']:
                latest = sorted(response_5xx['Datapoints'], key=lambda x: x['Timestamp'])[-1]
                error_5xx = latest['Average']

            metrics['error_rate'] = error_4xx + error_5xx

        except Exception as e:
            print(f"Error fetching error rates: {e}")
            metrics['error_rate'] = 0

        return metrics

    def list_medialive_channels(self) -> List[Dict]:
        """List all MediaLive channels."""
        try:
            medialive = boto3.client(
                'medialive',
                region_name=settings.aws_region,
                aws_access_key_id=settings.aws_access_key_id,
                aws_secret_access_key=settings.aws_secret_access_key
            )

            response = medialive.list_channels()
            return response.get('Channels', [])
        except Exception as e:
            print(f"Error listing MediaLive channels: {e}")
            return []
