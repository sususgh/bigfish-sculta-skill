# Copyright (c) 2026 sususgh — BigFish original integration code.
# Blender remains a separate GPL-licensed third-party application.
bl_info = {
    "name": "BigFish Local Controller",
    "author": "BigFish contributors",
    "version": (0, 1, 0),
    "blender": (3, 6, 0),
    "location": "Edit > Preferences > Add-ons",
    "description": "Authenticated loopback bridge for user-authorized BigFish Blender automation",
    "category": "3D View",
}

import bpy
import json
import queue
import secrets
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

_COMMANDS = queue.Queue()
_SERVER = None
_SERVER_THREAD = None
_STOP = threading.Event()
_PENDING = {}
_TOKEN = ""

class BigFishPreferences(bpy.types.AddonPreferences):
    bl_idname = __package__

    port: bpy.props.IntProperty(name="Local bridge port", default=8765, min=1024, max=65535)
    token: bpy.props.StringProperty(name="Bearer token", default="", subtype="PASSWORD")

    def draw(self, context):
        layout = self.layout
        layout.label(text="Only listens on 127.0.0.1. Never expose this port to a network.")
        layout.prop(self, "port")
        layout.prop(self, "token")
        layout.operator("bigfish_bridge.start")
        layout.operator("bigfish_bridge.stop")

class _Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def _reply(self, code, payload):
        raw = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path != "/health":
            return self._reply(404, {"ok": False, "error": "not_found"})
        self._reply(200, {"ok": True, "service": "bigfish-blender-bridge", "version": "0.1.0"})

    def do_POST(self):
        supplied = self.headers.get("Authorization", "")
        if not _TOKEN or not secrets.compare_digest(supplied, "Bearer " + _TOKEN):
            return self._reply(401, {"ok": False, "error": "unauthorized"})
        if self.path != "/command":
            return self._reply(404, {"ok": False, "error": "not_found"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 2 or length > 16384:
                return self._reply(413, {"ok": False, "error": "invalid_body_size"})
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(body, dict) or body.get("action") not in {"inspect", "add_primitive", "rename_active", "save_copy"}:
                return self._reply(400, {"ok": False, "error": "unsupported_action"})
            event = threading.Event()
            result = {}
            _COMMANDS.put((body, event, result))
            if not event.wait(30):
                return self._reply(504, {"ok": False, "error": "blender_operation_timeout"})
            self._reply(200 if result.get("ok") else 400, result)
        except Exception as exc:
            self._reply(400, {"ok": False, "error": str(exc)})

def _run_command():
    try:
        while True:
            body, event, result = _COMMANDS.get_nowait()
            try:
                action = body["action"]
                if action == "inspect":
                    result.update(ok=True, blender_version=bpy.app.version_string,
                                  file=bpy.data.filepath,
                                  objects=[{"name": o.name, "type": o.type} for o in bpy.context.scene.objects])
                elif action == "add_primitive":
                    kind = body.get("kind", "CUBE").upper()
                    if kind not in {"CUBE", "UV_SPHERE", "CYLINDER", "CONE", "TORUS", "MONKEY"}:
                        raise ValueError("kind must be CUBE, UV_SPHERE, CYLINDER, CONE, TORUS, or MONKEY")
                    name = str(body.get("name", "BigFish_" + kind.title()))[:64]
                    ops = {
                        "CUBE": bpy.ops.mesh.primitive_cube_add,
                        "UV_SPHERE": bpy.ops.mesh.primitive_uv_sphere_add,
                        "CYLINDER": bpy.ops.mesh.primitive_cylinder_add,
                        "CONE": bpy.ops.mesh.primitive_cone_add,
                        "TORUS": bpy.ops.mesh.primitive_torus_add,
                        "MONKEY": bpy.ops.mesh.primitive_monkey_add,
                    }
                    ops[kind]()
                    obj = bpy.context.object
                    obj.name = name
                    result.update(ok=True, created={"name": obj.name, "type": obj.type})
                elif action == "rename_active":
                    obj = bpy.context.view_layer.objects.active
                    if obj is None:
                        raise ValueError("no active object")
                    obj.name = str(body.get("name", "BigFish_Object"))[:64]
                    result.update(ok=True, renamed=obj.name)
                elif action == "save_copy":
                    path = body.get("path")
                    if not isinstance(path, str) or not path.lower().endswith(".blend"):
                        raise ValueError("path must end in .blend")
                    import os
                    path = os.path.abspath(os.path.expanduser(path))
                    if os.path.exists(path):
                        raise ValueError("refusing to overwrite existing file: " + path)
                    os.makedirs(os.path.dirname(path), exist_ok=True)
                    bpy.ops.wm.save_as_mainfile(filepath=path, copy=True)
                    result.update(ok=True, saved_copy=path)
            except Exception as exc:
                result.update(ok=False, error=str(exc))
            finally:
                event.set()
    except queue.Empty:
        pass
    return 0.05

class BIGFISH_OT_start(bpy.types.Operator):
    bl_idname = "bigfish_bridge.start"
    bl_label = "Start BigFish Local Bridge"
    def execute(self, context):
        global _SERVER, _SERVER_THREAD, _TOKEN
        if _SERVER:
            self.report({"INFO"}, "Bridge already running")
            return {"FINISHED"}
        prefs = context.preferences.addons[__package__].preferences
        if not prefs.token:
            prefs.token = secrets.token_urlsafe(32)
        try:
            _TOKEN = prefs.token
            _SERVER = ThreadingHTTPServer(("127.0.0.1", prefs.port), _Handler)
            _SERVER.daemon_threads = True
            _STOP.clear()
            _SERVER_THREAD = threading.Thread(target=_SERVER.serve_forever, daemon=True)
            _SERVER_THREAD.start()
            if not bpy.app.timers.is_registered(_run_command):
                bpy.app.timers.register(_run_command, first_interval=0.1, persistent=True)
            self.report({"INFO"}, "Bridge listening on 127.0.0.1:%d. Copy token from preferences." % prefs.port)
            return {"FINISHED"}
        except Exception as exc:
            _SERVER = None
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}

class BIGFISH_OT_stop(bpy.types.Operator):
    bl_idname = "bigfish_bridge.stop"
    bl_label = "Stop BigFish Local Bridge"
    def execute(self, context):
        global _SERVER, _SERVER_THREAD, _TOKEN
        if _SERVER:
            _SERVER.shutdown()
            _SERVER.server_close()
            _SERVER = None
            _SERVER_THREAD = None
        _TOKEN = ""
        if bpy.app.timers.is_registered(_run_command):
            bpy.app.timers.unregister(_run_command)
        self.report({"INFO"}, "BigFish bridge stopped")
        return {"FINISHED"}

_CLASSES = (BigFishPreferences, BIGFISH_OT_start, BIGFISH_OT_stop)

def register():
    for cls in _CLASSES:
        bpy.utils.register_class(cls)

def unregister():
    global _SERVER
    if _SERVER:
        _SERVER.shutdown()
        _SERVER.server_close()
        _SERVER = None
    if bpy.app.timers.is_registered(_run_command):
        bpy.app.timers.unregister(_run_command)
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
