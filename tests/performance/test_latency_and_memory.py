"""Performance tests for API response latency and process memory footprint."""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import psutil
from fastapi.testclient import TestClient

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from backend.app.main import app  # noqa: E402

client = TestClient(app)


def test_api_endpoints_latency_and_memory():
    proc = psutil.Process(os.getpid())
    mem_mb = proc.memory_info().rss / (1024 * 1024)
    assert mem_mb < 4096, f"Unexpectedly high memory footprint: {mem_mb:.1f} MB"

    t0 = time.perf_counter()
    r = client.get("/health")
    health_ms = (time.perf_counter() - t0) * 1000
    assert r.status_code == 200
    assert health_ms < 1000

    t1 = time.perf_counter()
    r2 = client.post("/api/chat", json={"message": "Chest pain emergency!", "use_slm": False})
    emerg_ms = (time.perf_counter() - t1) * 1000
    assert r2.status_code == 200
    assert emerg_ms < 500, f"Emergency escalation took too long: {emerg_ms:.1f} ms"
