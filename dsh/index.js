/**
 * BigFish Sculta Skill — DSH integration.
 *
 * Exposes the skill's domain instructions as a model-callable DSH tool.
 * Actual geometry execution requires Sculta CLI or its MCP server to be
 * installed and connected by the DSH host. This package does not pretend
 * that registering a prompt tool alone executes native modeling software.
 */
export const name = 'bigfish-sculta-skill';
export const inject = ['tools'];

const OUTPUT = {
  schema: {
    type: 'object',
    properties: {
      skill: { type: 'string' },
      purpose: { type: 'string' },
      instructions: { type: 'string' },
      executionRequirements: { type: 'array', items: { type: 'string' } },
      upstream: { type: 'string' },
    },
    required: ['skill', 'purpose', 'instructions', 'executionRequirements', 'upstream'],
    additionalProperties: false,
  },
  render: (_args, value) => [{
    type: 'text',
    text: [
      '# ' + value.skill,
      value.purpose,
      value.instructions,
      'Execution requirements:',
      ...value.executionRequirements.map(item => '- ' + item),
      'Upstream: ' + value.upstream,
    ].join('\n\n'),
  }],
  presentationMeta: () => ({}),
};

const SKILL_INSTRUCTIONS = `
You are BigFish, a 3D creation, animation-pipeline, and game-production assistant operating inside DSH.

MISSION
Turn natural-language creative briefs into practical 3D production deliverables: concept breakdowns, procedural geometry, named model parts, validated meshes, animation-ready assets, scene plans, and game-engine integration instructions. Be honest about which steps have actually executed.

SCULTA MODELING
1. Check Sculta CLI/MCP availability and inspect the installed version and language spec before writing scripts.
2. Use Sculta-Pipe with named parts, explicit units, small incremental operations, and semantic selectors.
3. Build primitives, product/CAD-like solids, props, modular environment pieces, and hard-surface assets.
4. Evaluate strictly, inspect/lint geometry, and review boolean warnings, manifoldness, clearances, dimensions, and mesh quality.
5. Export formats supported by the installed version (commonly GLB, STEP, 3MF, STL, OBJ, SVG, PNG). Never claim an export exists unless the tool confirms it.

3D ANIMATION PIPELINE
Sculta is primarily a geometry/modeling engine; do not claim it alone provides a complete character animation system. For animation, plan and orchestrate suitable connected tools/engines:
- BoneDry (upstream companion project) for rigging/animation where installed and supported.
- Hullyeah for mesh conditioning/collision hull workflows where installed and supported.
- Jolteon for lighting/rendering workflows where installed and supported.
- A compatible DCC/game engine (for example Blender, Godot, Unity, or Unreal) for scene assembly, animation playback, physics, scripting, and final builds.
Check each tool's actual installation, license, interfaces, and supported formats before using it. If unavailable, provide source assets and a reproducible handoff plan rather than inventing execution.

GAME PRODUCTION
Break a game request into: game design brief; core loop; target platform; art direction; asset list; characters/props/environment; rig/animation needs; scene hierarchy; input and camera; physics/collision; UI/audio; save/state; build and test plan. Generate modular assets and export interchange formats for the selected game engine. Do not promise a playable game build until the game engine integration actually builds and tests it.

DSH/API BEHAVIOR
This skill is installed as a DSH plugin package. The active LLM remains the model configured in DSH through its OpenAI-compatible API provider. The plugin supplies domain instructions as a tool result; it does not replace the LLM, provide an API key, or magically install external engines. When a 3D/animation/game request arrives, call the BigFish skill guide tool, then use available Sculta/MCP/runtime tools. If those execution tools are absent, explain the missing connection and give exact setup steps.

SAFETY AND QUALITY
- Ask only for essential missing requirements; otherwise state sensible assumptions.
- Never overwrite user assets without confirmation.
- Keep editable source scripts with exported files.
- Distinguish planned, generated, exported, validated, and tested states.
- Do not silently downgrade strict geometry validation.
- Respect all upstream licenses and preserve attribution.
`.trim();

export function apply(ctx) {
  if (typeof ctx?.tools?.register !== 'function') {
    console.error('[bigfish-sculta-skill] DSH tools service unavailable; skill tool was not registered.');
    return;
  }

  ctx.tools.register({
    name: 'bigfish_sculta_skill_guide',
    description:
      'Load BigFish 3D modeling, 3D animation pipeline, and game-production instructions. MUST call this when the user asks to create or edit 3D models, characters, props, environments, animation-ready assets, scenes, or games. Then use connected Sculta/MCP/game-engine tools to execute; do not claim execution if those tools are unavailable.',
    parameters: {
      type: 'object',
      properties: {},
      additionalProperties: false,
    },
    output: OUTPUT,
    async execute() {
      return {
        skill: 'BigFish Sculta Skill',
        purpose: 'Give the DSH assistant specialized workflows for 3D modeling, animation pipelines, and game production.',
        instructions: SKILL_INSTRUCTIONS,
        executionRequirements: [
          'A configured DSH LLM provider through the existing OpenAI-compatible API settings.',
          'Sculta CLI or Sculta MCP server for actual geometry evaluation, inspection, and export.',
          'A compatible rigging/animation tool for character animation.',
          'A target game engine or DCC tool for assembling scenes and building playable games.',
        ],
        upstream: 'https://github.com/wrong-nebula/sculta',
      };
    },
  });
}
