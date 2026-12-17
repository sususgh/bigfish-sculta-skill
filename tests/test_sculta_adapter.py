import tempfile
import unittest
import sys
from pathlib import Path
from unittest.mock import patch, Mock

from runtime.sculta_adapter import ScultaAdapter, ScultaConfig, ScultaError


class ScultaAdapterTests(unittest.TestCase):
    def make_adapter(self, root):
        return ScultaAdapter(ScultaConfig(
            workspace=Path(root), executable=sys.executable,
            use_npm_fallback=False))

    def test_workspace_rejects_escape(self):
        with tempfile.TemporaryDirectory() as root:
            adapter = self.make_adapter(root)
            with self.assertRaises(ScultaError):
                adapter._workspace_path("../outside.glb")

    def test_health_check_reports_version(self):
        with tempfile.TemporaryDirectory() as root:
            adapter = self.make_adapter(root)
            with patch("runtime.sculta_adapter.adapter.subprocess.run") as run:
                run.return_value = Mock(returncode=0, stdout="sculta 0.4.7\n", stderr="")
                result = adapter.health_check()
            self.assertTrue(result["ok"])
            self.assertEqual(result["version"], "sculta 0.4.7")

    def test_evaluate_requires_real_artifact(self):
        with tempfile.TemporaryDirectory() as root:
            adapter = self.make_adapter(root)
            def fake_run(args, **kwargs):
                output = Path(args[args.index("--out") + 1])
                output.parent.mkdir(parents=True, exist_ok=True)
                output.write_bytes(b"glTF")
                return Mock(returncode=0, stdout='{"ok": true}', stderr="")
            with patch("runtime.sculta_adapter.adapter.subprocess.run", side_effect=fake_run) as run:
                result = adapter.evaluate("part = box(1, 1, 1)", output="out/part.glb")
            self.assertTrue(result["ok"])
            self.assertTrue(result["artifacts"][0]["verified_exists"])
            self.assertFalse(run.call_args.kwargs["shell"])

    def test_mcp_config_is_root_confined_and_version_pinned(self):
        with tempfile.TemporaryDirectory() as root:
            adapter = ScultaAdapter(ScultaConfig(workspace=Path(root)))
            with patch("runtime.sculta_adapter.adapter.shutil.which", return_value="/usr/bin/npx"):
                cfg = adapter.mcp_server_config()
            self.assertEqual(cfg["args"][2], "sculta-3d@0.4.7")
            self.assertEqual(cfg["args"][-2], "--root")
            self.assertEqual(cfg["args"][-1], str(Path(root).resolve()))


if __name__ == "__main__":
    unittest.main()
