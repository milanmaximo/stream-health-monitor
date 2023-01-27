"""Tests for CloudWatch collectors."""
import pytest
from unittest.mock import Mock, patch
from src.collectors.cloudwatch import CloudWatchCollector


@pytest.fixture
def mock_cloudwatch_client():
    """Mock boto3 CloudWatch client."""
    with patch('boto3.client') as mock_client:
        yield mock_client


def test_cloudwatch_collector_initialization(mock_cloudwatch_client):
    """Test CloudWatch collector initializes correctly."""
    collector = CloudWatchCollector()
    assert collector.client is not None
    mock_cloudwatch_client.assert_called_once()


def test_get_medialive_metrics_returns_dict(mock_cloudwatch_client):
    """Test MediaLive metrics returns dictionary."""
    mock_client = Mock()
    mock_client.get_metric_statistics.return_value = {
        'Datapoints': [
            {'Timestamp': '2023-01-01T00:00:00Z', 'Average': 5000000.0}
        ]
    }
    mock_cloudwatch_client.return_value = mock_client

    collector = CloudWatchCollector()
    metrics = collector.get_medialive_metrics('test-channel-id')

    assert isinstance(metrics, dict)
    assert 'input_bitrate' in metrics or 'output_errors' in metrics


def test_get_medialive_metrics_handles_no_data(mock_cloudwatch_client):
    """Test MediaLive metrics handles missing data gracefully."""
    mock_client = Mock()
    mock_client.get_metric_statistics.return_value = {'Datapoints': []}
    mock_cloudwatch_client.return_value = mock_client

    collector = CloudWatchCollector()
    metrics = collector.get_medialive_metrics('test-channel-id')

    assert metrics.get('input_bitrate', 0) == 0
    assert metrics.get('output_errors', 0) == 0


def test_get_cloudfront_metrics_returns_dict(mock_cloudwatch_client):
    """Test CloudFront metrics returns dictionary."""
    mock_client = Mock()
    mock_client.get_metric_statistics.return_value = {
        'Datapoints': [
            {'Timestamp': '2023-01-01T00:00:00Z', 'Sum': 1000.0}
        ]
    }
    mock_cloudwatch_client.return_value = mock_client

    collector = CloudWatchCollector()
    metrics = collector.get_cloudfront_metrics('test-distribution-id')

    assert isinstance(metrics, dict)
    assert 'requests' in metrics or 'error_rate' in metrics
