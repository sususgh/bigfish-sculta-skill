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


@mcp.tool()
def blender_create_plane(size: float = 2.0, location: list[float] | None = None, name: str = "DSH_Plane") -> dict:
    """Create a plane mesh."""
    return _call("POST", "/execute", {"action": "create_plane", "params": {"size": size, "location": location or [0, 0, 0], "name": name}})


@mcp.tool()
def blender_create_cone(size: float = 2.0, location: list[float] | None = None, name: str = "DSH_Cone") -> dict:
    """Create a cone mesh."""
    return _call("POST", "/execute", {"action": "create_cone", "params": {"size": size, "location": location or [0, 0, 0], "name": name}})


@mcp.tool()
def blender_create_torus(size: float = 2.0, location: list[float] | None = None, name: str = "DSH_Torus") -> dict:
    """Create a torus mesh."""
    return _call("POST", "/execute", {"action": "create_torus", "params": {"size": size, "location": location or [0, 0, 0], "name": name}})


@mcp.tool()
def blender_create_monkey(size: float = 2.0, location: list[float] | None = None, name: str = "DSH_Suzanne") -> dict:
    """Create Blender's Suzanne monkey-head mesh, useful as a test asset."""
    return _call("POST", "/execute", {"action": "create_monkey", "params": {"size": size, "location": location or [0, 0, 0], "name": name}})


@mcp.tool()
def blender_select_object(name: str) -> dict:
    """Select an object by exact name and make it active."""
    return _call("POST", "/execute", {"action": "select_object", "params": {"name": name}})


@mcp.tool()
def blender_add_modifier(kind: str, name: str = "", width: float = 0.1, segments: int = 3,
                         levels: int = 2, render_levels: int = 3, thickness: float = 0.05,
                         count: int = 2, offset: list[float] | None = None,
                         ratio: float = 0.5, x: bool = True, y: bool = False, z: bool = False) -> dict:
    """Add an allowlisted BEVEL, SUBSURF, SOLIDIFY, MIRROR, ARRAY, DECIMATE, or WEIGHTED_NORMAL modifier to the active object."""
    params = {"kind": kind, "name": name or kind.title(), "width": width, "segments": segments,
              "levels": levels, "render_levels": render_levels, "thickness": thickness,
              "count": count, "offset": offset or [1, 0, 0], "ratio": ratio, "x": x, "y": y, "z": z}
    return _call("POST", "/execute", {"action": "add_modifier", "params": params})


@mcp.tool()
def blender_apply_modifier(name: str) -> dict:
    """Apply a named modifier on the active mesh object in Object Mode; this is destructive to the modifier stack."""
    return _call("POST", "/execute", {"action": "apply_modifier", "params": {"name": name}})


@mcp.tool()
def blender_shade_smooth() -> dict:
    """Set all polygons on the active mesh to smooth shading."""
    return _call("POST", "/execute", {"action": "shade_smooth", "params": {}})


@mcp.tool()
def blender_set_pbr_material(base_color: list[float], metallic: float = 0.0, roughness: float = 0.5,
                             name: str = "DSH_PBR") -> dict:
    """Create and assign a Principled BSDF material to the active object."""
    return _call("POST", "/execute", {"action": "set_pbr_material", "params": {
        "base_color": base_color, "metallic": metallic, "roughness": roughness, "name": name}})


@mcp.tool()
def blender_insert_transform_keyframe(frame: int) -> dict:
    """Insert location, rotation and scale keyframes for the active object at a frame."""
    return _call("POST", "/execute", {"action": "insert_transform_keyframe", "params": {"frame": frame}})


@mcp.tool()
def blender_set_frame_range(start: int = 1, end: int = 120) -> dict:
    """Set the scene animation frame range."""
    return _call("POST", "/execute", {"action": "set_frame_range", "params": {"start": start, "end": end}})


@mcp.tool()
def blender_render_still(filepath: str, image_format: str = "PNG") -> dict:
    """Render the current scene to an explicit image filepath. A camera and render engine must be configured."""
    return _call("POST", "/execute", {"action": "render_still", "params": {"filepath": filepath, "format": image_format}})


@mcp.tool()
def blender_create_mesh(name: str, vertices: list[list[float]], faces: list[list[int]]) -> dict:
    """Create a custom mesh from vertex coordinates and polygon index lists. Limit: 50,000 vertices/faces."""
    return _call("POST", "/execute", {"action": "create_mesh", "params": {
        "name": name, "vertices": vertices, "faces": faces}})


@mcp.tool()
def blender_uv_smart_project(margin: float = 0.02) -> dict:
    """Create UVs for the active mesh using Blender Smart UV Project."""
    return _call("POST", "/execute", {"action": "uv_smart_project", "params": {"margin": margin}})


@mcp.tool()
def blender_create_basic_rig(name: str, bones: list[dict]) -> dict:
    """Create an armature from named bone definitions. Each bone: {name, head:[x,y,z], tail:[x,y,z], parent?:name}. Active object must be the character mesh; automatic weights are attempted."""
    return _call("POST", "/execute", {"action": "create_basic_rig", "params": {"name": name, "bones": bones}})


@mcp.tool()
def blender_insert_pose_keyframe(bone: str, frame: int) -> dict:
    """Insert location, rotation and scale keyframes for a named pose bone on the active armature."""
    return _call("POST", "/execute", {"action": "insert_pose_keyframe", "params": {"bone": bone, "frame": frame}})

if __name__ == "__main__":
    mcp.run()
