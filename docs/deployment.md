# Deployment Guide

## AWS ECS Deployment

### Prerequisites

- AWS CLI configured
- ECR repository created
- ECS cluster running
- IAM role for ECS task execution

### Steps

#### 1. Build and Push Docker Image

```bash
# Login to ECR
aws ecr get-login-password --region eu-central-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.eu-central-1.amazonaws.com

# Build image
docker build -t stream-health-monitor:latest .

# Tag for ECR
docker tag stream-health-monitor:latest <account-id>.dkr.ecr.eu-central-1.amazonaws.com/stream-health-monitor:latest

# Push to ECR
docker push <account-id>.dkr.ecr.eu-central-1.amazonaws.com/stream-health-monitor:latest
```

#### 2. Create ECS Task Definition

```json
{
  "family": "stream-health-monitor",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "executionRoleArn": "arn:aws:iam::<account-id>:role/ecsTaskExecutionRole",
  "taskRoleArn": "arn:aws:iam::<account-id>:role/streamMonitorTaskRole",
  "containerDefinitions": [
    {
      "name": "stream-monitor",
      "image": "<account-id>.dkr.ecr.eu-central-1.amazonaws.com/stream-health-monitor:latest",
      "portMappings": [
        {"containerPort": 8000, "protocol": "tcp"}
      ],
      "environment": [
        {"name": "AWS_REGION", "value": "eu-central-1"},
        {"name": "PORT", "value": "8000"},
        {"name": "CHECK_INTERVAL", "value": "60"}
      ],
      "secrets": [
        {
          "name": "SNS_TOPIC_ARN",
          "valueFrom": "arn:aws:secretsmanager:eu-central-1:<account-id>:secret:stream-monitor/sns-topic"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/stream-health-monitor",
          "awslogs-region": "eu-central-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

#### 3. Create ECS Service

```bash
aws ecs create-service \
  --cluster production-cluster \
  --service-name stream-health-monitor \
  --task-definition stream-health-monitor:1 \
  --desired-count 2 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx,subnet-yyy],securityGroups=[sg-xxx],assignPublicIp=DISABLED}" \
  --load-balancers "targetGroupArn=arn:aws:elasticloadbalancing:eu-central-1:<account-id>:targetgroup/stream-monitor/xxx,containerName=stream-monitor,containerPort=8000"
```

## Environment Variables

Required:
- `AWS_REGION` - AWS region
- `SNS_TOPIC_ARN` - SNS topic for alerts

Optional:
- `PORT` - API port (default: 8000)
- `CHECK_INTERVAL` - Monitoring interval in seconds (default: 60)
- `ALERT_THRESHOLD_BITRATE` - Bitrate threshold (default: 1000000)
- `ALERT_THRESHOLD_ERRORS` - Error threshold (default: 10)

## IAM Permissions

Task role needs:
- `cloudwatch:GetMetricStatistics`
- `medialive:ListChannels`
- `sns:Publish`

## Monitoring

- Check ECS service metrics in CloudWatch
- Monitor API health: `GET /health`
- Prometheus metrics: `GET /metrics`

## Scaling

Configure auto-scaling based on CPU/memory:

```bash
aws application-autoscaling register-scalable-target \
  --service-namespace ecs \
  --scalable-dimension ecs:service:DesiredCount \
  --resource-id service/production-cluster/stream-health-monitor \
  --min-capacity 2 \
  --max-capacity 10
```

## Troubleshooting

- Check CloudWatch Logs: `/ecs/stream-health-monitor`
- Verify IAM permissions
- Test SNS topic manually
- Check security groups allow ECS to reach AWS APIs
