"""Opt-in real CLI smoke tests. Set BIGFISH_SCULTA_SMOKE=1 to run."""
import os
import tempfile
import unittest
from pathlib import Path

from runtime.sculta_adapter import ScultaAdapter, ScultaConfig, ScultaError


@unittest.skipUnless(os.environ.get("BIGFISH_SCULTA_SMOKE") == "1",
                     "set BIGFISH_SCULTA_SMOKE=1 to run upstream Sculta integration tests")
class ScultaCliSmokeTests(unittest.TestCase):
    def test_native_or_npx_cli_end_to_end(self):
        with tempfile.TemporaryDirectory() as root:
            adapter = ScultaAdapter(ScultaConfig(
                workspace=Path(root), package_version="0.4.7",
                timeout_seconds=180))
            health = adapter.health_check()
            self.assertTrue(health["ok"])
            result = adapter.evaluate(
                "part = box(1, 1, 1)",
                output="artifacts/cube.glb",
                strict=True,
                render="artifacts/cube.png")
            self.assertTrue(result["ok"])
            self.assertEqual({x["format"] for x in result["artifacts"]}, {"glb", "png"})
            if len(adapter._cli) == 1:
                inspect = adapter.inspect("artifacts/cube.glb")
                self.assertTrue(inspect["ok"])


if __name__ == "__main__":
    unittest.main()
