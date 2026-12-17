import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const runtimeEntry = path.resolve(here, "../dist/index.js");
const workspace = path.resolve(here, "../../.bigfish-ci-workspace");
const runBlender = process.argv.includes("--blender");

const transport = new StdioClientTransport({
  command: process.execPath,
  args: [runtimeEntry],
  env: { ...process.env, BIGFISH_WORKSPACE: workspace }
});
const client = new Client({ name: "bigfish-runtime-ci", version: "0.1.0" });

function readToolJson(result, name) {
  if (result.isError) throw new Error(`${name} returned an MCP error: ${JSON.stringify(result.content)}`);
  const textBlock = result.content?.find((item) => item.type === "text");
  if (!textBlock || typeof textBlock.text !== "string") throw new Error(`${name} returned no text result.`);
  return JSON.parse(textBlock.text);
}

try {
  await client.connect(transport);
  const listed = await client.listTools();
  const names = new Set(listed.tools.map((tool) => tool.name));
  for (const required of ["bigfish_status", "sculta_smoke_test", "blender_pipeline_test"]) {
    if (!names.has(required)) throw new Error(`Required MCP tool missing: ${required}`);
  }

  const status = readToolJson(await client.callTool({ name: "bigfish_status", arguments: {} }), "bigfish_status");
  console.log("BIGFISH_STATUS_OK", JSON.stringify({ runtime: status.runtime, node: status.node }));

  if (runBlender) {
    const result = readToolJson(await client.callTool({
      name: "blender_pipeline_test",
      arguments: { output_name: "ci-blender-pipeline" }
    }), "blender_pipeline_test");
    if (result.state !== "artifact-verified" || !Array.isArray(result.artifacts) || result.artifacts.length < 3) {
      throw new Error("Blender MCP test did not verify all expected artifacts.");
    }
    console.log("BIGFISH_BLENDER_MCP_OK", JSON.stringify(result.artifacts));
  } else {
    const result = readToolJson(await client.callTool({
      name: "sculta_smoke_test",
      arguments: { output_name: "ci-sculta-mcp" }
    }), "sculta_smoke_test");
    if (result.state !== "artifact-verified" || !result.artifact || result.bytes < 100) {
      throw new Error("Sculta MCP tool did not verify a non-empty GLB.");
    }
    console.log("BIGFISH_SCULTA_MCP_OK", JSON.stringify(result));
  }
} finally {
  await client.close().catch(() => {});
}
