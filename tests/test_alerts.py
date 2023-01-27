"""Tests for SNS alert notifier."""
import pytest
from unittest.mock import Mock, patch
from src.alerts.sns_notifier import SNSNotifier, AlertRules


@pytest.fixture
def mock_sns_client():
    """Mock boto3 SNS client."""
    with patch('boto3.client') as mock_client:
        yield mock_client


def test_sns_notifier_initialization(mock_sns_client):
    """Test SNS notifier initializes."""
    notifier = SNSNotifier(topic_arn='arn:aws:sns:eu-central-1:123456789:test')
    assert notifier.topic_arn is not None
    assert notifier.client is not None


def test_send_alert_success(mock_sns_client):
    """Test sending alert successfully."""
    mock_client = Mock()
    mock_client.publish.return_value = {'MessageId': 'test-message-id'}
    mock_sns_client.return_value = mock_client

    notifier = SNSNotifier(topic_arn='arn:aws:sns:eu-central-1:123456789:test')
    result = notifier.send_alert(
        stream_id='test-stream',
        service='medialive',
        alert_type='bitrate_low',
        message='Test alert'
    )

    assert result is True
    mock_client.publish.assert_called_once()


def test_send_alert_without_topic_arn():
    """Test sending alert without topic ARN configured."""
    notifier = SNSNotifier(topic_arn='')
    result = notifier.send_alert(
        stream_id='test-stream',
        service='medialive',
        alert_type='bitrate_low',
        message='Test alert'
    )

    assert result is False


def test_alert_rules_check_medialive_healthy():
    """Test MediaLive health check for healthy stream."""
    notifier = Mock()
    rules = AlertRules(notifier)

    metrics = {
        'input_bitrate': 5000000,  # 5 Mbps - healthy
        'output_errors': 0
    }

    is_healthy = rules.check_medialive_health('test-channel', metrics)
    assert is_healthy is True
    assert notifier.send_alert.call_count == 0


def test_alert_rules_check_medialive_unhealthy():
    """Test MediaLive health check for unhealthy stream."""
    notifier = Mock()
    rules = AlertRules(notifier)

    metrics = {
        'input_bitrate': 100000,  # Low bitrate
        'output_errors': 20  # High errors
    }

    is_healthy = rules.check_medialive_health('test-channel', metrics)
    assert is_healthy is False
    assert notifier.send_alert.call_count > 0
