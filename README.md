# ops-port-sentinel

Service readiness waiter polling TCP/HTTP/file probes with backoff and structured diagnostics.
A Python package for DevOps, observability, and release operations that runs locally, with a test suite designed to pass completely offline.

## Problem

Deploy scripts need a reliable "ready yet?" signal instead of fixed sleeps. This sentinel polls with exponential backoff until the probe passes or the timeout expires.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Wait for a port:

```bash
ops-port-sentinel tcp 127.0.0.1 8080 --timeout 60
```

3. Wait for HTTP or a file, as JSON:

```bash
ops-port-sentinel http https://example.com/health --timeout 30 --json
ops-port-sentinel file /tmp/app.ready --json
```

## Architecture

`Sentinel` wraps any zero-arg probe callable; delays grow by a factor up to a cap and are clamped by the remaining deadline. TCP uses `socket.create_connection`, HTTP accepts 2xx/redirect statuses, and file probes check existence. Results report readiness, attempts, and elapsed time (or the last error).

## Usage

```python
from ops_port_sentinel import wait_for_tcp

print(wait_for_tcp("127.0.0.1", 8080, timeout_seconds=30))
```

CLI commands: `tcp HOST PORT`, `http URL`, and `file PATH`, each with `--timeout SECONDS` and `--json`. Exit code is `1` on timeout.

## License

Apache-2.0. See [LICENSE](LICENSE).
