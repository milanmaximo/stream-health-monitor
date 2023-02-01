#!/usr/bin/env python3
"""
Stream Health Monitor - Main Application

Monitors AWS streaming infrastructure health and exposes metrics.
"""
import os
import asyncio
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import PlainTextResponse
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
import uvicorn

from .collectors.cloudwatch import CloudWatchCollector
from .exporters.prometheus import PrometheusExporter
from .alerts.sns_notifier import SNSNotifier, AlertRules
from .config import settings

app = FastAPI(
    title="Stream Health Monitor",
    description="AWS streaming infrastructure monitoring",
    version="1.0.0"
)

# Initialize components
cloudwatch = CloudWatchCollector()
prometheus_exporter = PrometheusExporter()
sns_notifier = SNSNotifier()
alert_rules = AlertRules(sns_notifier)

# Store monitored streams in memory (in production, use database)
monitored_streams = {
    "medialive_channels": [],
    "cloudfront_distributions": []
}


@app.on_event("startup")
async def startup_event():
    """Start background monitoring tasks."""
    asyncio.create_task(monitor_streams_background())


async def monitor_streams_background():
    """Background task to monitor streams periodically."""
    while True:
        try:
            # Monitor MediaLive channels
            for channel_id in monitored_streams["medialive_channels"]:
                metrics = cloudwatch.get_medialive_metrics(channel_id)
                prometheus_exporter.update_medialive_metrics(channel_id, metrics)
                alert_rules.check_medialive_health(channel_id, metrics)

            # Monitor CloudFront distributions
            for dist_id in monitored_streams["cloudfront_distributions"]:
                metrics = cloudwatch.get_cloudfront_metrics(dist_id)
                prometheus_exporter.update_cloudfront_metrics(dist_id, metrics)
                alert_rules.check_cloudfront_health(dist_id, metrics)

        except Exception as e:
            print(f"Error in monitoring loop: {e}")

        await asyncio.sleep(settings.check_interval)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "stream-health-monitor",
        "version": "1.0.0",
        "monitored_streams": {
            "medialive_channels": len(monitored_streams["medialive_channels"]),
            "cloudfront_distributions": len(monitored_streams["cloudfront_distributions"])
        }
    }


@app.get("/metrics", response_class=PlainTextResponse)
async def metrics():
    """Prometheus metrics endpoint."""
    return generate_latest()


@app.get("/api/streams")
async def list_streams():
    """List all monitored streams."""
    return {
        "medialive_channels": monitored_streams["medialive_channels"],
        "cloudfront_distributions": monitored_streams["cloudfront_distributions"],
        "count": len(monitored_streams["medialive_channels"]) + len(monitored_streams["cloudfront_distributions"])
    }


@app.post("/api/streams/medialive/{channel_id}")
async def add_medialive_channel(channel_id: str):
    """Add MediaLive channel to monitoring."""
    if channel_id not in monitored_streams["medialive_channels"]:
        monitored_streams["medialive_channels"].append(channel_id)
        return {"message": f"Added MediaLive channel {channel_id} to monitoring"}
    return {"message": f"Channel {channel_id} already monitored"}


@app.post("/api/streams/cloudfront/{distribution_id}")
async def add_cloudfront_distribution(distribution_id: str):
    """Add CloudFront distribution to monitoring."""
    if distribution_id not in monitored_streams["cloudfront_distributions"]:
        monitored_streams["cloudfront_distributions"].append(distribution_id)
        return {"message": f"Added CloudFront distribution {distribution_id} to monitoring"}
    return {"message": f"Distribution {distribution_id} already monitored"}


@app.get("/api/streams/{stream_id}/status")
async def get_stream_status(stream_id: str):
    """Get real-time health status for a specific stream."""
    # Check MediaLive
    if stream_id in monitored_streams["medialive_channels"]:
        metrics = cloudwatch.get_medialive_metrics(stream_id)
        is_healthy = alert_rules.check_medialive_health(stream_id, metrics)
        return {
            "stream_id": stream_id,
            "service": "medialive",
            "status": "healthy" if is_healthy else "unhealthy",
            "metrics": metrics
        }

    # Check CloudFront
    if stream_id in monitored_streams["cloudfront_distributions"]:
        metrics = cloudwatch.get_cloudfront_metrics(stream_id)
        is_healthy = alert_rules.check_cloudfront_health(stream_id, metrics)
        return {
            "stream_id": stream_id,
            "service": "cloudfront",
            "status": "healthy" if is_healthy else "unhealthy",
            "metrics": metrics
        }

    raise HTTPException(status_code=404, detail="Stream not found in monitoring")


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        reload=True,
        log_level="info"
    )
