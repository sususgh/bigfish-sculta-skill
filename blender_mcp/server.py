"""BigFish MCP tools for the local DSH Blender bridge."""
import json
import os
import urllib.error
import urllib.request

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("bigfish-blender")


def _call(method: str, path: str, payload=None):
    base = os.environ.get("DSH_BLENDER_URL", "http://127.0.0.1:8765").rstrip("/")
    token = os.environ.get("DSH_BLENDER_TOKEN", "")
    if not token:
        raise RuntimeError("DSH_BLENDER_TOKEN is not set. Configure the same token in Blender add-on preferences.")
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {"Accept": "application/json", "Authorization": "Bearer " + token}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(base + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=35) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Cannot reach Blender at {base}. Open Blender and start DSH Bridge. Details: {exc}") from exc


@mcp.tool()
def blender_health() -> dict:
    """Check whether the local Blender control add-on is running."""
    return _call("GET", "/health")


@mcp.tool()
def blender_available_actions() -> dict:
    """List the allowlisted actions supported by the installed Blender bridge."""
    return _call("GET", "/tools")


@mcp.tool()
def blender_inspect_scene() -> dict:
    """Read Blender scene object names, types, transforms, dimensions, and materials."""
    return _call("POST", "/execute", {"action": "inspect_scene", "params": {}})


@mcp.tool()
def blender_create_cube(size: float = 2.0, location: list[float] | None = None, name: str = "DSH_Cube") -> dict:
    """Create a cube in the active Blender scene."""
    return _call("POST", "/execute", {"action": "create_cube", "params": {"size": size, "location": location or [0, 0, 0], "name": name}})


@mcp.tool()
def blender_create_uv_sphere(size: float = 2.0, location: list[float] | None = None, name: str = "DSH_Sphere") -> dict:
    """Create a UV sphere in the active Blender scene."""
    return _call("POST", "/execute", {"action": "create_uv_sphere", "params": {"size": size, "location": location or [0, 0, 0], "name": name}})


@mcp.tool()
def blender_create_cylinder(size: float = 2.0, location: list[float] | None = None, name: str = "DSH_Cylinder") -> dict:
    """Create a cylinder in the active Blender scene."""
    return _call("POST", "/execute", {"action": "create_cylinder", "params": {"size": size, "location": location or [0, 0, 0], "name": name}})


@mcp.tool()
def blender_set_active_material_color(rgba: list[float], name: str = "DSH_Material") -> dict:
    """Assign a new Principled material and viewport color to the active object. rgba is four values from 0 to 1."""
    return _call("POST", "/execute", {"action": "set_active_material_color", "params": {"rgba": rgba, "name": name}})


@mcp.tool()
def blender_set_active_transform(location: list[float] | None = None, rotation: list[float] | None = None, scale: list[float] | None = None) -> dict:
    """Set location, Euler rotation (radians), and/or scale of the active Blender object."""
    params = {}
    if location is not None: params["location"] = location
    if rotation is not None: params["rotation"] = rotation
    if scale is not None: params["scale"] = scale
    return _call("POST", "/execute", {"action": "set_active_transform", "params": params})


@mcp.tool()
def blender_rename_active(name: str) -> dict:
    """Rename the active Blender object."""
    return _call("POST", "/execute", {"action": "rename_active", "params": {"name": name}})


@mcp.tool()
def blender_save_project(filepath: str) -> dict:
    """Save the current Blender project to an explicit .blend path. This writes a file."""
    return _call("POST", "/execute", {"action": "save_blend", "params": {"filepath": filepath}})


if __name__ == "__main__":
    mcp.run()
