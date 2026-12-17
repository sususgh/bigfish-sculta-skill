import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { execFile } from "node:child_process";
import { promisify } from "node:util";
import { mkdir, mkdtemp, readdir, readFile, rm, stat, writeFile } from "node:fs/promises";
import path from "node:path";
import os from "node:os";
import { z } from "zod";

const execFileAsync = promisify(execFile);
const workspaceRoot = path.resolve(process.env.BIGFISH_WORKSPACE || path.join(os.homedir(), "BigFish-Workspace"));
const timeoutMs = Number(process.env.BIGFISH_COMMAND_TIMEOUT_MS || 180_000);

function withinWorkspace(candidate: string): string {
  const resolved = path.resolve(workspaceRoot, candidate);
  if (resolved !== workspaceRoot && !resolved.startsWith(workspaceRoot + path.sep)) {
    throw new Error("Requested path escapes the configured BigFish workspace.");
  }
  return resolved;
}

async function run(command: string, args: string[], cwd: string, env: NodeJS.ProcessEnv = {}) {
  const result = await execFileAsync(command, args, {
    cwd,
    encoding: "utf8",
    env: { ...process.env, ...env },
    timeout: timeoutMs,
    maxBuffer: 2 * 1024 * 1024,
    windowsHide: true,
    shell: process.platform === "win32"
  });
  return { stdout: result.stdout.trim(), stderr: result.stderr.trim() };
}

function toolText(value: unknown) {
  return { content: [{ type: "text" as const, text: JSON.stringify(value, null, 2) ?? String(value) }] };
}

async function probeHealth(urlValue: string | undefined, label: string) {
  if (!urlValue) return { state: "not-configured", detail: `Set the corresponding ${label} health URL to enable this adapter.` };
  let url: URL;
  try { url = new URL(urlValue); } catch { return { state: "configuration-error", detail: "Health URL is not a valid URL." }; }
  if (!["http:", "https:"].includes(url.protocol)) return { state: "configuration-error", detail: "Only HTTP(S) health URLs are supported." };
  try {
    const response = await fetch(url, { method: "GET", signal: AbortSignal.timeout(8000) });
    const body = (await response.text()).slice(0, 500);
    return { state: response.ok ? "reachable" : "unhealthy", status: response.status, response_excerpt: body };
  } catch (error) {
    return { state: "unreachable", detail: error instanceof Error ? error.message : String(error) };
  }
}

async function findBlender() {
  const configured = process.env.BLENDER_BIN;
  const command = configured || (process.platform === "win32" ? "blender.exe" : "blender");
  try {
    const result = await run(command, ["--version"], workspaceRoot);
    return { available: true, command, version: result.stdout.split("\n")[0] || "version output unavailable" };
  } catch (error) {
    return { available: false, command, detail: error instanceof Error ? error.message : String(error) };
  }
}

const server = new McpServer({ name: "bigfish-runtime", version: "0.1.0" });

server.tool(
  "bigfish_status",
  "Report BigFish runtime, workspace and backend discovery without installing anything.",
  {},
  async () => {
    await mkdir(workspaceRoot, { recursive: true });
    const blender = await findBlender();
    const ai3d = await probeHealth(process.env.BIGFISH_AI3D_HEALTH_URL, "BIGFISH_AI3D");
    const pbr = await probeHealth(process.env.BIGFISH_PBR_HEALTH_URL, "BIGFISH_PBR");
    return toolText({
      runtime: "available",
      node: process.version,
      platform: process.platform,
      workspace: workspaceRoot,
      sculta: { mode: "npx-on-demand", package: "sculta-3d", state: "not-yet-smoke-tested" },
      blender,
      ai3d,
      pbr,
      note: "Health reachability is not proof of successful model inference or artifact generation."
    });
  }
);

server.tool(
  "sculta_smoke_test",
  "Run a real minimal Sculta CLI geometry test and verify the exported GLB artifact.",
  { output_name: z.string().regex(/^[a-zA-Z0-9_-]{1,48}$/).default("sculta-smoke") },
  async ({ output_name }) => {
    await mkdir(workspaceRoot, { recursive: true });
    const outputDir = withinWorkspace(output_name);
    await mkdir(outputDir, { recursive: true });
    const sourceFile = path.join(outputDir, "part.sculta");
    const outputFile = path.join(outputDir, "part.glb");
    await writeFile(sourceFile, "part = box(2, 2, 1)\n", "utf8");
    const npx = process.platform === "win32" ? "npx.cmd" : "npx";
    const result = await run(npx, ["-y", "sculta-3d", "eval", "--strict", "--out", outputFile, sourceFile], outputDir);
    const fileInfo = await stat(outputFile);
    if (!fileInfo.isFile() || fileInfo.size < 100) throw new Error("Sculta exited successfully but the GLB artifact is missing or unexpectedly small.");
    return toolText({
      state: "artifact-verified",
      backend: "Sculta CLI / sculta-3d",
      source: path.relative(workspaceRoot, sourceFile),
      artifact: path.relative(workspaceRoot, outputFile),
      bytes: fileInfo.size,
      stdout: result.stdout.slice(0, 4000),
      stderr: result.stderr.slice(0, 2000),
      note: "This smoke test verifies CLI execution and non-empty GLB output. It does not replace a DSH MCP tools/list or in-chat tool-call test."
    });
  }
);

server.tool(
  "blender_status",
  "Detect Blender and return its version. No installation is performed.",
  {},
  async () => toolText(await findBlender())
);

server.tool(
  "blender_pipeline_test",
  "Run a real Blender background test that creates UV geometry, base-color and roughness textures, a simple armature and keyframed motion, then exports a GLB.",
  { output_name: z.string().regex(/^[a-zA-Z0-9_-]{1,48}$/).default("blender-pipeline-smoke") },
  async ({ output_name }) => {
    await mkdir(workspaceRoot, { recursive: true });
    const blender = await findBlender();
    if (!blender.available) throw new Error("Blender is not available. Install Blender or set BLENDER_BIN, then retry.");
    const outputDir = withinWorkspace(output_name);
    await mkdir(outputDir, { recursive: true });
    const scriptFile = path.join(outputDir, "bigfish_blender_test.py");
    const glbFile = path.join(outputDir, "animated_pbr_test.glb");
    const script = String.raw`
import bpy, os, math
from mathutils import Quaternion

out = os.environ["BIGFISH_TEST_DIR"]
os.makedirs(out, exist_ok=True)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

# Mesh with UVs
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0, location=(0, 0, 0))
mesh_obj = bpy.context.object
mesh_obj.name = "BigFish_TestMesh"
mesh_obj.data.name = "BigFish_TestMeshData"

# Build simple 2x2 pixel texture maps and save them as real PNG files.
def make_image(name, filename, rgba):
    img = bpy.data.images.new(name, width=2, height=2, alpha=True)
    img.pixels = rgba * 4
    img.filepath_raw = os.path.join(out, filename)
    img.file_format = "PNG"
    img.save()
    return img

base = make_image("BigFish_BaseColor", "base_color.png", [0.12, 0.42, 0.82, 1.0])
rough = make_image("BigFish_Roughness", "roughness.png", [0.65, 0.65, 0.65, 1.0])
mat = bpy.data.materials.new("BigFish_PBR_Test")
mat.use_nodes = True
nodes = mat.node_tree.nodes
links = mat.node_tree.links
bsdf = nodes.get("Principled BSDF")
tex_base = nodes.new("ShaderNodeTexImage")
tex_base.image = base
links.new(tex_base.outputs["Color"], bsdf.inputs["Base Color"])
tex_rough = nodes.new("ShaderNodeTexImage")
tex_rough.image = rough
tex_rough.image.colorspace_settings.name = "Non-Color"
links.new(tex_rough.outputs["Color"], bsdf.inputs["Roughness"])
mesh_obj.data.materials.append(mat)

# One-bone armature and keyframed rotation.
arm_data = bpy.data.armatures.new("BigFish_TestRig")
arm = bpy.data.objects.new("BigFish_TestRig", arm_data)
bpy.context.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
arm.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bone = arm_data.edit_bones.new("Root")
bone.head = (0, 0, 0)
bone.tail = (0, 0, 1)
bpy.ops.object.mode_set(mode="OBJECT")
group = mesh_obj.vertex_groups.new(name="Root")
group.add(list(range(len(mesh_obj.data.vertices))), 1.0, "REPLACE")
modifier = mesh_obj.modifiers.new("BigFish_Armature", "ARMATURE")
modifier.object = arm
mesh_obj.parent = arm
pose_bone = arm.pose.bones["Root"]
pose_bone.rotation_mode = "XYZ"
pose_bone.rotation_euler[1] = 0
pose_bone.keyframe_insert(data_path="rotation_euler", frame=1)
pose_bone.rotation_euler[1] = math.radians(25)
pose_bone.keyframe_insert(data_path="rotation_euler", frame=12)
pose_bone.rotation_euler[1] = 0
pose_bone.keyframe_insert(data_path="rotation_euler", frame=24)
scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 24
scene.frame_set(1)
bpy.ops.file.pack_all()
bpy.ops.object.select_all(action="DESELECT")
mesh_obj.select_set(True)
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.gltf(filepath=os.path.join(out, "animated_pbr_test.glb"), export_format="GLB", export_animations=True, export_skins=True, export_materials="EXPORT")
print("BIGFISH_BLENDER_TEST_OK")
print("objects=" + str(len(scene.objects)))
print("frames=" + str(scene.frame_end))
`;
    await writeFile(scriptFile, script, "utf8");
    const result = await run(blender.command, ["-b", "--python", scriptFile], outputDir, { BIGFISH_TEST_DIR: outputDir });
    const glbInfo = await stat(glbFile);
    const baseInfo = await stat(path.join(outputDir, "base_color.png"));
    const roughInfo = await stat(path.join(outputDir, "roughness.png"));
    if (glbInfo.size < 100 || baseInfo.size < 20 || roughInfo.size < 20 || !result.stdout.includes("BIGFISH_BLENDER_TEST_OK")) {
      throw new Error("Blender process completed but one or more expected artifacts or success markers are missing.");
    }
    return toolText({
      state: "artifact-verified",
      backend: blender.version,
      artifacts: [
        { path: path.relative(workspaceRoot, glbFile), bytes: glbInfo.size },
        { path: path.relative(workspaceRoot, path.join(outputDir, "base_color.png")), bytes: baseInfo.size },
        { path: path.relative(workspaceRoot, path.join(outputDir, "roughness.png")), bytes: roughInfo.size }
      ],
      stdout: result.stdout.slice(-3000),
      note: "This verifies Blender UV/PBR-map packaging, a simple rig and keyframed animation export. It is not an AI texture or AI motion-generation test."
    });
  }
);

server.tool(
  "ai3d_backend_probe",
  "Check whether a configured AI 3D backend health endpoint is reachable. This does not run inference.",
  {},
  async () => toolText(await probeHealth(process.env.BIGFISH_AI3D_HEALTH_URL, "BIGFISH_AI3D"))
);

server.tool(
  "pbr_backend_probe",
  "Check whether a configured PBR texture backend health endpoint is reachable. This does not run texture inference.",
  {},
  async () => toolText(await probeHealth(process.env.BIGFISH_PBR_HEALTH_URL, "BIGFISH_PBR"))
);

server.tool(
  "artifact_list",
  "List files under the BigFish workspace, with paths relative to that workspace.",
  { subdirectory: z.string().regex(/^[a-zA-Z0-9_./-]*$/).default("") },
  async ({ subdirectory }) => {
    await mkdir(workspaceRoot, { recursive: true });
    const start = withinWorkspace(subdirectory || ".");
    const results: Array<{ path: string; bytes: number }> = [];
    async function walk(dir: string) {
      for (const entry of await readdir(dir, { withFileTypes: true })) {
        if (entry.isSymbolicLink()) continue;
        const full = path.join(dir, entry.name);
        if (entry.isDirectory()) await walk(full);
        else if (entry.isFile()) {
          const info = await stat(full);
          results.push({ path: path.relative(workspaceRoot, full), bytes: info.size });
          if (results.length >= 500) return;
        }
      }
    }
    await walk(start);
    return toolText({ workspace: workspaceRoot, files: results, truncated: results.length >= 500 });
  }
);

await mkdir(workspaceRoot, { recursive: true });
const transport = new StdioServerTransport();
await server.connect(transport);
