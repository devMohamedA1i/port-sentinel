"""Service readiness waiter with TCP/HTTP/file probes and exponential backoff."""

from __future__ import annotations

import socket
import time
import urllib.parse
import urllib.request
from pathlib import Path


def backoff_delays(initial=0.5, factor=2.0, maximum=8.0, count=10):
    delays = []
    current = float(initial)
    for _ in range(count):
        delays.append(min(current, maximum))
        current *= factor
    return delays


def tcp_probe(host, port, timeout=2.0):
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except OSError:
        return False


def http_probe(url, timeout=2.0, ok_statuses=(200, 204, 301, 302)):
    if urllib.parse.urlparse(str(url)).scheme.lower() not in {"http", "https"}:
        return False
    try:
        request = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status in ok_statuses
    except Exception:
        return False


def file_probe(path):
    return Path(path).exists()


class Sentinel:
    def __init__(
        self,
        probe,
        timeout_seconds=60.0,
        initial_delay=0.5,
        factor=2.0,
        max_delay=8.0,
        sleeper=time.sleep,
        clock=time.monotonic,
    ):
        if timeout_seconds <= 0:
            raise ValueError("timeout must be positive")
        self.probe = probe
        self.timeout_seconds = float(timeout_seconds)
        self.initial_delay = float(initial_delay)
        self.factor = float(factor)
        self.max_delay = float(max_delay)
        self.sleeper = sleeper
        self.clock = clock
        self.attempts = 0
        self.last_error = None

    def wait(self):
        deadline = self.clock() + self.timeout_seconds
        delay = self.initial_delay
        while True:
            self.attempts += 1
            try:
                if self.probe():
                    return {
                        "ready": True,
                        "attempts": self.attempts,
                        "elapsed": round(self.clock() - (deadline - self.timeout_seconds), 4),
                    }
            except Exception as exc:
                self.last_error = str(exc)
            remaining = deadline - self.clock()
            if remaining <= 0:
                return {"ready": False, "attempts": self.attempts, "error": self.last_error}
            self.sleeper(min(delay, max(0.0, remaining)))
            delay = min(delay * self.factor, self.max_delay)


def wait_for_tcp(host, port, timeout_seconds=60.0, **kwargs):
    return Sentinel(lambda: tcp_probe(host, port), timeout_seconds=timeout_seconds, **kwargs).wait()


def wait_for_http(url, timeout_seconds=60.0, **kwargs):
    return Sentinel(lambda: http_probe(url), timeout_seconds=timeout_seconds, **kwargs).wait()


def wait_for_file(path, timeout_seconds=60.0, **kwargs):
    return Sentinel(lambda: file_probe(path), timeout_seconds=timeout_seconds, **kwargs).wait()
