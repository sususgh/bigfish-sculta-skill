#!/usr/bin/env python3
"""Smoke-test the installed PowerShell launcher using the MCP stdio protocol."""
from __future__ import annotations

import argparse
import json
import queue
import subprocess
import threading
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--launcher", required=True)
    parser.add_argument("--install-root", required=True)
    args = parser.parse_args()
    launcher = str(Path(args.launcher).resolve())
    install_root = str(Path(args.install_root).resolve())
    proc = subprocess.Popen(
        [
            "powershell.exe",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            launcher,
            "-InstallRoot",
            install_root,
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        encoding="utf-8",
        bufsize=1,
    )
    lines: queue.Queue[str | None] = queue.Queue()

    def read_stdout() -> None:
        assert proc.stdout is not None
        for line in proc.stdout:
            lines.put(line)
        lines.put(None)

    threading.Thread(target=read_stdout, daemon=True).start()

    def send(message: dict) -> None:
        assert proc.stdin is not None
        proc.stdin.write(json.dumps(message, separators=(",", ":")) + "\n")
        proc.stdin.flush()

    def receive() -> dict:
        try:
            line = lines.get(timeout=30)
        except queue.Empty as exc:
            raise RuntimeError("Timed out waiting for MCP stdio response.") from exc
        if line is None:
            raise RuntimeError(f"MCP launcher exited early with code {proc.poll()}.")
        return json.loads(line)

    try:
        send({
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "bigfish-runtime-probe", "version": "0.1.0"},
            },
        })
        initialized = receive()
        if "error" in initialized or not isinstance(initialized.get("result"), dict):
            raise RuntimeError(f"MCP initialize failed: {initialized}")

        send({"jsonrpc": "2.0", "method": "notifications/initialized"})
        send({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        listed = receive()
        tools = listed.get("result", {}).get("tools", [])
        names = {tool.get("name") for tool in tools}
        if "achieve" not in names:
            raise RuntimeError(f"BigFish achieve tool missing; tools reported: {sorted(names)}")

        send({
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "achieve", "arguments": {"catalog": "planner"}},
        })
        called = receive()
        result = called.get("result")
        if "error" in called or not isinstance(result, dict) or result.get("isError") is True:
            raise RuntimeError(f"BigFish achieve catalog call failed: {called}")
        print("PASS: PowerShell launcher completed MCP initialize, tools/list, and achieve(catalog=planner).")
        return 0
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=5)


if __name__ == "__main__":
    raise SystemExit(main())
