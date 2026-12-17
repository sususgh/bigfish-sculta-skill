"""Opt-in real Sculta MCP handshake and tool-list verification."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest


@unittest.skipUnless(os.environ.get("BIGFISH_SCULTA_MCP_SMOKE") == "1",
                     "set BIGFISH_SCULTA_MCP_SMOKE=1 to run upstream MCP integration test")
class ScultaMcpSmokeTests(unittest.TestCase):
    def test_stdio_server_exposes_four_upstream_tools(self):
        npx = shutil.which("npx")
        self.assertIsNotNone(npx, "Node.js/npx is required for MCP smoke test")
        with tempfile.TemporaryDirectory() as root:
            requests = [
                {"jsonrpc": "2.0", "id": 1, "method": "initialize",
                 "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                            "clientInfo": {"name": "bigfish-smoke", "version": "0.1"}}},
                {"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}},
                {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
                {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                 "params": {"name": "eval", "arguments": {
                     "code": "part = box(1, 1, 1)",
                     "strict": True,
                     "out": ["artifacts/mcp-cube.glb"]}}},
            ]
            payload = "".join(json.dumps(x) + "\n" for x in requests)
            proc = subprocess.run(
                [npx, "-y", "-p", "sculta-3d@0.4.7", "sculta-mcp", "--root", root],
                input=payload, text=True, capture_output=True, timeout=90, shell=False)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            messages = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
            tool_reply = next(x for x in messages if x.get("id") == 2)
            names = {x["name"] for x in tool_reply["result"]["tools"]}
            self.assertEqual(names, {"eval", "inspect", "tx", "export"})
            eval_reply = next(x for x in messages if x.get("id") == 3)
            self.assertFalse(eval_reply["result"].get("isError", False), eval_reply)
            self.assertTrue((__import__("pathlib").Path(root) / "artifacts" / "mcp-cube.glb").is_file())


if __name__ == "__main__":
    unittest.main()
