# Copyright (c) 2026 sususgh — BigFish original integration code.
"""Command-line client for the BigFish Blender local bridge. Python 3.9+, stdlib only."""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request

def request(port, token, method, payload=None):
    url = f"http://127.0.0.1:{port}{method}"
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {"Accept": "application/json"}
    if data is not None:
        headers["Content-Type"] = "application/json"
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, data=data, headers=headers, method="GET" if data is None else "POST")
    try:
        with urllib.request.urlopen(req, timeout=35) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        try:
            detail = exc.read().decode("utf-8")
        except Exception:
            detail = str(exc)
        raise RuntimeError(f"Blender bridge HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError("Cannot reach Blender. Enable the BigFish add-on and start its local bridge in Blender.") from exc

def main():
    parser = argparse.ArgumentParser(description="BigFish Blender Controller (local authorized session)")
    parser.add_argument("--port", type=int, default=int(os.environ.get("BIGFISH_BLENDER_PORT", "8765")))
    parser.add_argument("--token", default=os.environ.get("BIGFISH_BLENDER_TOKEN", ""))
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("health")
    sub.add_parser("inspect")
    add = sub.add_parser("add")
    add.add_argument("--kind", choices=["CUBE", "UV_SPHERE", "CYLINDER", "CONE", "TORUS", "MONKEY"], default="CUBE")
    add.add_argument("--name", default="BigFish_Object")
    rename = sub.add_parser("rename")
    rename.add_argument("name")
    save = sub.add_parser("save-copy")
    save.add_argument("path", help="Destination .blend path; existing file will not be overwritten by this client.")
    args = parser.parse_args()
    try:
        if args.command == "health":
            result = request(args.port, "", "/health")
        else:
            if not args.token:
                raise RuntimeError("Set BIGFISH_BLENDER_TOKEN or pass --token (copy it from Blender add-on preferences).")
            if args.command == "inspect":
                payload = {"action": "inspect"}
            elif args.command == "add":
                payload = {"action": "add_primitive", "kind": args.kind, "name": args.name}
            elif args.command == "rename":
                payload = {"action": "rename_active", "name": args.name}
            else:
                path = os.path.abspath(os.path.expanduser(args.path))
                if os.path.exists(path):
                    raise RuntimeError("Refusing to overwrite an existing file: " + path)
                payload = {"action": "save_copy", "path": path}
            result = request(args.port, args.token, "/command", payload)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0 if result.get("ok") else 1
    except Exception as exc:
        print("BigFish Blender Controller error:", exc, file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
