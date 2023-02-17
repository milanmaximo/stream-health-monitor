#!/bin/bash
# Local testing script with mock AWS endpoints

set -e

echo "Starting LocalStack for AWS mocking..."
docker-compose up -d localstack

echo "Waiting for LocalStack to be ready..."
sleep 5

echo "Setting up test environment..."
export AWS_ACCESS_KEY_ID=test
export AWS_SECRET_ACCESS_KEY=test
export AWS_REGION=eu-central-1
export AWS_ENDPOINT=http://localhost:4566
export SNS_TOPIC_ARN=arn:aws:sns:eu-central-1:000000000000:test-topic

echo "Creating test SNS topic..."
aws --endpoint-url=http://localhost:4566 sns create-topic --name test-topic

echo "Running application..."
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000
