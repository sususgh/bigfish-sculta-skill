import json
import unittest
from unittest.mock import patch, Mock

from runtime.orchestrator import BackendRegistry, BackendRecord, TaskRouter, RoutingError


class RegistryRouterTests(unittest.TestCase):
    def test_sculta_backend_routes_only_after_health_registration(self):
        registry = BackendRegistry()
        registry.register(BackendRecord(
            id="sculta.geometry", display_name="Sculta", route="A",
            capabilities=["geometry.create"], source_repository="https://github.com/wrong-nebula/sculta",
            installed=True, health="ok"))
        router = TaskRouter(registry)
        self.assertEqual(router.route_task({"capability": "geometry.create"}).id, "sculta.geometry")

    def test_unavailable_preferred_backend_is_rejected(self):
        registry = BackendRegistry.with_core_backends()
        with self.assertRaises(RoutingError):
            TaskRouter(registry).route_geometry()

    def test_blender_health_probe_uses_loopback_and_registers_ready_backend(self):
        registry = BackendRegistry()
        response = Mock()
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        response.read.return_value = json.dumps({
            "ok": True, "version": "0.1.0"
        }).encode("utf-8")
        with patch("urllib.request.urlopen", return_value=response) as open_url:
            record = registry.register_blender_controller(port=8765)
        open_url.assert_called_once()
        self.assertTrue(open_url.call_args.args[0].startswith("http://127.0.0.1:8765/"))
        self.assertTrue(record.installed)
        self.assertEqual(record.health, "ok")
        self.assertEqual(TaskRouter(registry).route_blender().id, "blender.controller")


if __name__ == "__main__":
    unittest.main()
