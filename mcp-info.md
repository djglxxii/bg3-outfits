### Blender (highest relevance)
Multiple mature options exist for controlling a live Blender session (modeling, weight painting, UVs, materials, export, Python execution, viewport feedback, etc.):

- **Official experimental**: Blender Lab MCP server (blender.org/lab/mcp-server). Aimed at Blender 5.1+. Lightweight, focused on scene analysis, documentation lookup, and Python against the open file.
- **Popular community**:
  - [ahujasid/blender-mcp](https://github.com/ahujasid/blender-mcp) (very widely used). Live scene control, materials, screenshots/renders for visual feedback, asset downloads, and AI 3D generation hooks (Hyper3D Rodin, Hunyuan3D, Tripo, etc.).
  - Others with large tool sets: `mcp-blender` (RFingAdam), `blender-mcp-ultra` (carlosh7), `blender-mcp` (6xvl), Blender Agent Bridge, blenderlens-mcp, and more.

These are especially useful for the cleanup, retopology, weight-transfer, and testing stages after AI mesh generation.

### AI 3D generation tools
- **Meshy**: Official MCP server `@meshy-ai/meshy-mcp-server` (npm / GitHub: meshy-dev/meshy-mcp-server). Supports text-to-3D, image-to-3D, multi-view, remesh, retexture, rig, animate, convert, download, etc. Requires a Meshy API key (Pro plan or higher).
- **Tripo**: MCP servers exist (including community/official-style ones such as tripo-mcp variants). Some integrate with the Tripo Blender addon.
- **Hyper3D Rodin**: Official hosted MCP at `https://api.hyper3d.com/api/mcp`. Supports generation, status checks, and downloads (works with Claude Code, Codex, etc.). Also appears as a backend in several Blender MCP servers. Local/API-based options exist as well.
- **Hunyuan3D**: Commonly exposed through Blender MCP servers (e.g., ahujasid’s) rather than a standalone popular MCP.

### Substance Painter / texturing
Community MCP servers are available that drive a local Substance 3D Painter instance (project inspection, baking, layer/smart-material authoring, export, etc.):

- Examples include elliezu/SubstancePainterMCP, jwang47/substance-painter-mcp, parodyband/painter-mcp, and dcc-mcp-substance3d-painter variants.
- These typically require Painter running with remote scripting enabled and a Python bridge.

These pair well with Volno’s BG3 shaders for validating material response before packing maps.

### BG3-specific / Lslib / Multitool ecosystem
- **bg3-data-mcp** (by holypolarpanda7): A purpose-built MCP server for Baldur’s Gate 3 modding. It provides layered game-data lookup (reading base-game paks via LSLib’s Divine.exe plus your mod layers), static checks, Script Extender integration for live testing/hot-loading, packing and deployment, Toolkit export helpers, and more. This is the closest match to the Multitool/Lslib side of the traditional pipeline.

A more general `game-modding-mcp` also includes basic BG3 Mod Manager (BG3MM) load-order tools.

### Tools with limited or no dedicated MCP coverage
- No prominent dedicated MCP servers were found for BG3-Equipment-Generator (ByteBard), Lazy Tailor, Outfit Builder, Volno’s Texture Toolbox, chaiNNer, or the Multitool GUI itself (beyond the data-layer capabilities in bg3-data-mcp).
- Concept-art tools (Flux, Midjourney, etc.) are usually accessed via their own APIs, image generators, or general MCP image tools rather than specialized game-asset MCPs.

### Practical notes
Most of these are local (stdio + a Blender/Painter add-on or bridge listening on localhost) or hosted (Meshy, Rodin). Setup typically involves installing the server, pointing your MCP client at it, and (where needed) enabling the corresponding add-on or supplying an API key.

For the hybrid workflow outlined previously, the highest-value MCP combinations are:
1. Meshy / Rodin / Tripo MCP → generate initial mesh.
2. Blender MCP → retopologize, weight-transfer from a donor, UV, vertex-color, test.
3. Substance Painter MCP + Volno shaders → texture and pack BM/NM/PM/MSK.
4. bg3-data-mcp → validate data, pack, deploy, and test via Script Extender.

These can meaningfully accelerate the AI-assisted stages while still relying on traditional BG3-specific steps for final compatibility. Availability and maturity evolve quickly, so check the respective GitHub repositories or official docs for the latest install instructions and tool lists.