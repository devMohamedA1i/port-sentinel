"""CLI for ops-port-sentinel."""

from __future__ import annotations

import argparse
import json

from . import __version__
from .core import wait_for_file, wait_for_http, wait_for_tcp


def build_parser():
    p = argparse.ArgumentParser(prog="ops-port-sentinel", description="Wait for service readiness.")
    sub = p.add_subparsers(dest="command", required=True)
    tcp = sub.add_parser("tcp", help="wait for a TCP port")
    tcp.add_argument("host")
    tcp.add_argument("port", type=int)
    http = sub.add_parser("http", help="wait for an HTTP endpoint")
    http.add_argument("url")
    file_cmd = sub.add_parser("file", help="wait for a file to appear")
    file_cmd.add_argument("path")
    for cmd in (tcp, http, file_cmd):
        cmd.add_argument("--timeout", type=float, default=60.0)
        cmd.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.command == "tcp":
        result = wait_for_tcp(args.host, args.port, timeout_seconds=args.timeout)
    elif args.command == "http":
        result = wait_for_http(args.url, timeout_seconds=args.timeout)
    else:
        result = wait_for_file(args.path, timeout_seconds=args.timeout)
    print(
        json.dumps(result, indent=2)
        if args.json
        else f"ready={result['ready']} attempts={result['attempts']}"
    )
    return 0 if result["ready"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
