#!/usr/bin/env python3
"""
Stream Health Monitor - Main Application

Monitors AWS streaming infrastructure health and exposes metrics.
"""
import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
import uvicorn

app = FastAPI(
    title="Stream Health Monitor",
    description="AWS streaming infrastructure monitoring",
    version="1.0.0"
)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "stream-health-monitor",
        "version": "1.0.0"
    }


@app.get("/metrics", response_class=PlainTextResponse)
async def metrics():
    """Prometheus metrics endpoint."""
    return generate_latest()


@app.get("/api/streams")
async def list_streams():
    """List all monitored streams."""
    return {
        "streams": [],
        "count": 0,
        "message": "No streams configured yet"
    }


@app.get("/api/streams/{stream_id}/status")
async def get_stream_status(stream_id: str):
    """Get health status for a specific stream."""
    # Placeholder - will implement CloudWatch integration
    return {
        "stream_id": stream_id,
        "status": "unknown",
        "message": "CloudWatch integration pending"
    }


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        reload=True,
        log_level="info"
    )
