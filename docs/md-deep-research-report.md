# AI Agents and Automated Workflows for Marvelous Designer: What Actually Works in 2023–2026

## Executive summary

The state of AI automation for Marvelous Designer changed materially in 2025–2026. Earlier workflows mostly used AI **around** MD—ChatGPT for explaining patternmaking, generative-image tools for ideation, Blender/Substance/Unreal for downstream processing, and GUI automation for repetitive exports. By late 2026, Marvelous Designer has a documented Python API covering import/export, fabrics, patterns and utility/simulation operations; `.py` plug-ins can be registered directly in the application; and several independent developers have built Model Context Protocol bridges that let Claude-, Codex-, Cursor- and other MCP-capable agents invoke those APIs. citeturn864417search1turn864417search2turn240621search0

The highest-confidence conclusion is that **API-mediated agents are substantially more promising than pure computer-use agents**. MD's Python API exposes deterministic garment operations—including pattern inspection/manipulation, sewing-related operations, simulation settings, saving/export, screenshots and material inspection—so an agent can reason about structured state instead of locating tiny UI controls visually. MD 2026.1's documentation update added 139 functions and explicitly cleaned up APIs inherited from CLO that do not actually work in MD. citeturn864417search4turn864417search7

There is now evidence of genuine end-to-end agentic garment creation rather than merely proof-of-concept code. In September 2026, 3D artist Hirokazu Yokohara publicly demonstrated GPT-6 Astra driving Marvelous Designer through an MCP/API-style workflow to construct a maid outfit from patterns. His own commentary is important: basic garment construction from a visual reference could work surprisingly well, but complex frills, bows and detailing required many correction prompts; he described the agent as knowledgeable and capable with tools, but prone to getting trapped in local mistakes. A separate demonstrated workflow combined MD's Python API with computer control to reconstruct clothing from a single character reference, including 2D patterns, assembly, layering and cloth simulation. These are strong demonstrations, but not evidence of unattended production reliability. citeturn993130search0turn993130reddit5turn993130reddit6turn993130search4

The most mature practical architecture today is therefore **LLM → typed/local tool layer → MD Python API → snapshot/state feedback → corrective iteration**. The agent should use the GUI only for operations that the API cannot reach. This architecture appears in several independent MCP implementations, including Laboon2501's MarvelousDesigner-MCP, ysk424's `marvelous-designer-mcp`, and the broader DCC-MCP adapter. citeturn240621search0turn240621search1turn715017search6

CLO3D is relevant but must not be conflated with MD. The applications share substantial API ancestry, but their exposed capabilities differ. Marvelous Designer's 2026.1 documentation explicitly removed CLO-only functionality such as grading, shirring, tech-pack pattern categories, colorways, CLO-specific widgets and REST calls. CLO-focused MCP projects consequently demonstrate what the shared ecosystem can do, but some of their tools cannot simply be transferred into MD. citeturn799406search5turn864417search8

The second major finding is that **file interchange remains the backbone of reliable production automation**. OBJ/FBX remain useful for static meshes; Alembic for baked simulation/cache transfer; USD has become especially important for Unreal Engine because MD can export garment geometry, materials and Chaos Cloth simulation data. Unreal 5.4-era users nevertheless reported brittle version-specific behavior involving seams, materials and disabled cloth simulation, and Marvelous Designer now explicitly documents Chaos Cloth compatibility constraints across MD/UE versions. citeturn954155search3turn954155search4turn954155search5turn105122search0

Finally, AI is also becoming native to MD rather than only external. Marvelous Designer's AI Studio includes AI Texture and Graphic generators, AI Pose Generator, and—since 2025.1—AI Pattern Drafter. Pattern Drafter can derive a parametric starter pattern from text or a schematic sketch, but its currently documented supported garment families are still limited, and avatar matching is constrained to MD default avatars. This is useful as a starting-point generator rather than evidence that pattern engineering has been solved. citeturn715017search4turn954155search1turn954155search2

The practical takeaway is: **AI can now construct and modify real, editable MD garments, but expert supervision is still required wherever garment topology, sewing logic, fit, layering or simulation becomes nontrivial.** The best current systems treat AI as an extremely fast junior technical artist operating a deterministic tool surface—not as a one-shot "image to production garment" generator. citeturn993130search0turn993130reddit5turn240621search8

## Working methods

### Python scripting and MCP agents

Marvelous Designer's official Python scripting surface is now the strongest automation foundation. The current API documentation organizes capabilities into `EXPORT_API`, `IMPORT_API`, `FABRIC_API`, `PATTERN_API` and `UTILITY_API`, and Python files can be opened in MD's Python Editor or registered as plug-ins. MD's API documentation covers Windows and macOS, while the separate Enterprise Linux release also advertises Python automation for batch import/export, simulation settings and repetitive workflows. citeturn864417search1turn864417search3turn240621search13turn799406search4

The API is broad enough to support genuinely agentic workflows. It exposes scripted OBJ and Alembic export, snapshot capture, simulation-quality and timestep control, animation recording/frame control, UV operations, pattern/sewing operations, material inspection and avatar measurements. MD 2026.1 added many more functions and removed declarations that were present in inherited bindings but did not actually work. citeturn677332view0turn864417search7turn799406search5

**Laboon2501/MarvelousDesigner-MCP** is currently one of the clearest working implementations. It connects an MCP-capable client to MD through a local listener and requires Windows, MD 2026.0.315 with Python plug-ins, and Python 3.10+. Its installation flow registers an MD-side listener through the Plug-in Manager, after which an external agent can invoke structured tools through the MCP server. This is more credible than a README-only design because it specifies an exact tested host version and a concrete installation path. citeturn240621search0

**ysk424/marvelous-designer-mcp** takes a simpler approach: an MCP server communicates over localhost TCP with a Python listener running inside MD's embedded interpreter. Its biggest drawback is architectural—the listener blocks MD's GUI thread, so the application becomes unresponsive while the agent bridge is listening. That repository explicitly documents this as expected behavior, making it a useful example of why embedding asynchronous agent control inside DCC applications is harder than merely exposing a socket. citeturn240621search1turn993130search1

**DCC-MCP's Marvelous Designer adapter** takes a more constrained, production-minded approach. Rather than letting the model execute arbitrary Python, it exposes typed operations such as inspecting patterns, creating a bounded rectangular pattern, running a limited number of simulation steps, saving ZPRJ files and exporting OBJ/FBX/Alembic artifacts. Its repository is unusually careful about its evidence boundary: it states that its initial integration targets the documented 2025 API but that licensed-host acceptance had not yet been completed. That makes it technically interesting but weaker evidence of production use than the live-tested MCP implementations. citeturn715017search3turn715017search6turn240621search2

The broader lesson from these implementations is that agent tooling benefits enormously from **bounded, typed commands**. A tool like `create_pattern`, `get_pattern_geometry`, `sew_edges`, `simulate`, `capture_snapshot` or `export_obj` gives an LLM both a clear action vocabulary and machine-readable feedback. An unconstrained "run arbitrary Python" bridge is more flexible, but also easier for the agent to break, harder to validate and more dangerous for production assets. This is an inference from the contrasting design choices of the projects above. citeturn240621search0turn240621search1turn715017search6

### GUI and computer-use agents

Pure GUI automation exists, but the evidence suggests it should be regarded as a fallback layer rather than the primary interface. A 2026 public demonstration of GPT-6 Astra plus Marvelous Designer reportedly combined Python API calls with computer-use operations specifically because some interactions remained awkward or inaccessible through the API. The creator described the setup as MD-side scripts plus screen operation rather than a permanently resident MCP server. citeturn993130search4turn993130reddit6

This hybrid model addresses a real gap: DCC interfaces contain stateful operations—selection, arrangement, view manipulation, context-sensitive editors and modal dialogs—that are painful to expose comprehensively through an API. Yet vision-driven clicking is intrinsically more fragile than API calls because screen position, workspace layout, dialogs and application versions can change. The strongest demonstrations therefore use computer control selectively while retaining Python for geometry and simulation work. citeturn993130search4turn993130search1

A concrete CLO example illustrates the same strategy. `mcp-for-clo3d` uses native/plugin APIs for most operations but invokes Windows UI Automation for nesting when the CLO API requires a UI state to be initialized. That is a useful model for MD automation as well: use programmatic APIs by default and introduce UI automation only where the formal surface is missing or malfunctioning. citeturn105122search10

### File-based and DCC pipelines

For production pipelines, files remain more robust than direct live control. MD's official API supports scripted OBJ and Alembic export; its standard UI supports USD import/export; and USD can carry garment meshes, materials, textures, animation and garment simulation information. Alembic carries baked object/cache/normal/animation data and is still the straightforward choice when the downstream package only needs the simulated result rather than editable pattern semantics. citeturn677332view0turn954155search4turn954155search5

For **Unreal Engine**, USD is currently the most interesting bridge. Marvelous Designer's official 2024.1 tutorial demonstrates exporting a garment with simulation data to Unreal's Chaos Cloth pipeline, while the later MD/MetaHuman workflow documents direct compatibility constraints. MD 2025.0 Chaos Cloth USD data is documented as compatible with UE 5.4; MD 2025.2 with UE 5.6 and later; UE 5.5 is explicitly called out as incompatible for this simulation-data workflow. citeturn715017youtube9turn105122search0

This pipeline is useful but not "fire and forget." One Unreal user found that imported MD garments appeared correct but simulation remained suspended until `p.ClothPhysics` was enabled. Another saw panel seams disconnect immediately on simulation; the cause turned out to be exporting frozen garments from MD. A third spent roughly half a day diagnosing broken-looking materials in UE 5.5 and traced it to changes in imported USD material parent behavior. These are representative integration failures: the asset may import successfully while semantic simulation state is wrong. citeturn105122search4turn105122search5turn105122search6

Marvelous Designer's newer Unreal guidance recommends dividing complicated clothing into **skinned, simulation and render meshes** rather than expecting a single high-detail garment to serve every purpose. Its LiveSync integration can reduce repetitive import/export for cinematic workflows, while USD simulation data is aimed at real-time Chaos Cloth. That distinction is important for automation: an agent should choose a pipeline according to whether the output needs baked animation, realtime cloth or merely a rendered mesh. citeturn105122search2

For **Blender/Maya/Houdini/Substance** workflows, the persistent bottleneck is topology rather than file transfer. MD's built-in retopology lets an artist draw lower-resolution topology on patterns, but it is not an automatic game-ready retopology system. Users still report using external remeshing, manual topology, data-transfer techniques or decimation depending on whether UVs and baked animation must survive. citeturn105122search3turn417821reddit9turn105122search8

This is especially relevant to AI agents. Generating a garment in MD is only the first half of many production tasks. If the result must become a low-poly deforming game mesh, an agent also has to understand topology, UV preservation, skinning, morphs, render-vs-sim meshes and downstream engine constraints. Reddit discussions around Unreal modular-character pipelines repeatedly frame clothing creation and fitting as more time-consuming than merely acquiring or importing a mesh. citeturn417821reddit7

### AI-generated patterns, poses and design inputs

Marvelous Designer itself now contains AI-assisted generation. The **AI Pattern Drafter**, added in 2025.1, can take text or a flat schematic image, infer measurements and generate a parametric starter pattern. The documented AI mode currently supports T-shirts, pants and skirts; schematic black-line-on-white garment images are recommended for best results. In 2026.1, Pattern Drafter gained avatar matching, but only for default MD avatars. citeturn954155search1turn954155search6

The **AI Pose Generator**, also introduced in 2025.1, accepts text or an uploaded full-body image and produces an MD `.pos` avatar pose. This is a useful automation primitive because it turns a difficult manual rig/pose task into a text/image-conditioned operation, although the feature remains labelled Beta. citeturn954155search2

AI Studio also exposes AI Texture and Graphic generators. These are not autonomous garment agents, but they reduce manual creation of fabric/graphic source assets and therefore make agentic workflows more complete: an external agent can generate geometry through the API while MD-native AI creates visual materials and pose references. citeturn715017search4

CLO provides a useful adjacent comparison. CLO's official 2025 Pattern Drafter tutorial explicitly demonstrates "Sketch to Pattern," while CLO's support documentation tells users they can use CLO AI Chat or the Python API source to generate Python code. These features reinforce the direction of travel, but CLO's API contains capabilities that MD does not, so demonstrations should not be assumed portable line-for-line. citeturn738969youtube4turn864417search9turn799406search5

## Notable tutorials and resources

The highest-signal official tutorial is **Marvelous Designer's "USD to Unreal Engine Chaos Cloth Workflow"** from June 25, 2024. It walks through MD 2024.1 garment export using the USD simulation-data option and Unreal cloth-asset setup. It is reliable for the versions shown, but users should not extrapolate it blindly to UE 5.5 or newer MD builds because later official compatibility guidance identifies version-specific constraints. citeturn715017youtube9turn105122search0

The official **Pattern Drafter documentation** is currently the best reference for MD-native AI garment generation. It separates ordinary measurement-driven drafting from AI sketch/text drafting, identifies supported garment categories, and documents the limitations of avatar matching. It is a stronger source than social-media demos because it describes what the shipping product is intended to support. citeturn954155search1

The official **MD Python API documentation** should be treated as the source of truth when building an agent. The 2026.1 changelog is especially valuable because it documents APIs that were removed after testing, CLO-only features that should not be used in MD, deprecated pattern JSON calls, and the forthcoming but not-yet-shipping GUI API. citeturn864417search1turn799406search5turn799406search6

For a hands-on AI setup, **Laboon2501/MarvelousDesigner-MCP** is the most directly actionable public repository found in this research. It specifies a tested MD version, installation commands, plug-in registration and the local agent-to-MD architecture. It is a much better experiment starting point than building screen automation from scratch. citeturn240621search0

**ysk424/marvelous-designer-mcp** is valuable as a transparent reference implementation because it shows exactly how the MCP server, localhost socket and embedded Python listener interact. Its documented GUI-freeze limitation also teaches an important engineering lesson about MD's embedded Python execution model. citeturn993130search1

**DCC-MCP Marvelous Designer** is worth studying if the intended application is a safer production agent rather than a hackable prototype. Its restricted tool surface, artifact hashing and bounded simulation approach are closer to how an automated studio pipeline should be designed, although its repository explicitly warns that live licensed-host acceptance was not yet verified. citeturn715017search6

On the CLO side, **ttiimmaacc/mcp-for-clo3d** is unusually informative because its README documents what *did not work* during live testing. In CLO 2025.2, the developer reports limitations around creating pins, folding/pleating, unrestricted 3D placement and editing/removing existing seams; some nominal SDK functions produced no effect. This is useful evidence that an API's existence does not guarantee useful behavior, and the same testing discipline should be applied to MD. citeturn240621search8

**clo3d-mcp-extended** demonstrates the upper end of what a domain-specific garment agent toolset can look like: it claims 170 tools covering pattern pieces, sewing, placement, materials, patches, graphics, topstitches, gathers, elastics and simulation, with live testing on CLO 2025.2.236/Windows 11. It should be treated as an adjacent reference architecture rather than a directly transferable MD implementation. citeturn240621search9

The September 2026 **Hirokazu Yokohara Astra + MD experiments** are arguably the best public evidence of how such systems feel in actual artistic use. Yokohara's summary is more valuable than the polished output: a basic garment from a photo could be generated quickly, but frills/ribbons caused prolonged correction cycles, and the model behaved like a highly knowledgeable but myopic junior artist. citeturn993130search0turn993130reddit5

A follow-on community experiment reported a similar pattern: feed the model the official API documentation and tutorials, use API calls for structured operations, and reserve UI interaction for fiddly or visually dependent tasks. That is consistent with the architecture seen in the strongest MCP projects. citeturn993130reddit7

## User sentiment and practical advice

User commentary converges on a useful distinction: **AI is already good at accelerating known workflows; it is not yet reliable at discovering garment construction from first principles without supervision.** The maid-outfit experiment reportedly needed many correction prompts, while another user trying to generate a specific fleece jacket with an AI/3D bridge gave up after roughly 13–14 iterations; a respondent said a jacket became workable after about 15. These figures are anecdotal rather than benchmarks, but they illustrate the current iteration burden. citeturn993130reddit5

People using AI successfully around CLO/MD frequently use it as a **knowledge amplifier**, not as direct software control. One CLO user who progressed from digital garments to real manufactured clothing described studying patternmaking books, using ChatGPT to explain unclear sections, creating custom avatars via DAZ, refining patterns in CLO and texturing in Substance Painter. That is a proven hybrid workflow, but AI's role is instructional rather than autonomous. citeturn417821reddit3

Another recurring sentiment is that clothing production is intrinsically labor-intensive. In an Unreal modular-character discussion, one developer explicitly described MD stitching as too tedious and preferred buying licensed clothing assets rather than creating them from scratch. The implication for agent design is significant: automating sewing, repetitive pattern construction and variant generation may deliver more value than trying to replace high-level aesthetic decisions. citeturn417821reddit7

Pattern generation remains sensitive to **fit logic rather than only appearance**. CLO users discussing automatic fitting note that auto-fit can distort existing pattern pieces to match another avatar instead of creating a pattern that obeys traditional patternmaking rules. AI-generated geometry can therefore look plausible while encoding poor manufacturing logic. citeturn417821reddit8

Topology is a second persistent pain point. Users still report that MD meshes can require manual or external retopology; automatic workflows may lose animation relationships or create meshes unsuitable for deformation. One Blender user in 2026 found that an MD-exported mesh caused RetopoFlow-specific interaction problems not present on ordinary Blender geometry. These experiences indicate that "agent generated successfully in MD" and "production ready downstream" are separate milestones. citeturn417821reddit9turn105122search7turn105122search8

Simulation automation is also vulnerable to hidden state. The Unreal examples—cloth physics disabled by a console variable, seams breaking because pieces were frozen, material interpretation changing across versions—are exactly the kind of failures that confuse autonomous agents because the visible symptom appears far from the real cause. Robust workflows therefore need explicit preflight checks rather than just "export and see if it works." citeturn105122search4turn105122search5turn105122search6

A practical agent should consequently verify state after every major operation: count and inspect pattern pieces after creation, validate seam endpoints, capture 2D and 3D snapshots, run a short bounded simulation, check for gross intersections, save a checkpoint, then continue. Several MCP projects independently implement variants of this inspect–act–verify loop. citeturn715017search3turn240621search8turn240621search9

Prompting also matters. Yokohara's comments imply that repeated, targeted correction works better than expecting a single high-level command to solve a complicated outfit. For agents, the analogous technical principle is to decompose "make this costume" into explicit stages—body block, major panels, sewing, initial placement, simulation, secondary layers, details, materials and export—so failures can be localized. This recommendation is an inference from the reported correction-heavy workflows and from how the MCP tools are structured. citeturn993130search0turn993130reddit5turn240621search0

## Gaps and open questions

The most important limitation is **incomplete automation coverage**. Marvelous Designer's API has expanded rapidly, but it still does not expose every interactive operation cleanly. The fact that 2026 demonstrations combine API calls with computer use, and that MD is preparing a dedicated GUI API after the 2026.1 release, shows that the automation surface is still evolving. The documented GUI module was not yet available in MD 2026.1; importing it would fail until a later update. citeturn993130search4turn799406search6

There is also a gap between **documented and operational APIs**. MD's own 2026.1 changelog says functions previously listed were removed because they were internal, CLO-only, unimplemented or ineffective. Community reports likewise include cases where a supposedly dialog-free export API still opened a dialog. Agents should therefore capability-test the exact application build rather than infer functionality solely from function names. citeturn799406search5turn799406search7

The runtime architecture remains awkward. One MCP implementation blocks MD's GUI while listening because the embedded Python environment does not schedule background threads in the expected way; another uses a more elaborate plug-in/listener mechanism. There is not yet a single vendor-supported agent protocol comparable to Blender's Python socket ecosystems or headless web APIs. citeturn240621search1turn240621search0

**Visual evaluation** remains under-specified. An agent can capture snapshots, but determining whether cloth looks "correct" requires reasoning about drape, collisions, symmetry, style, tension and fit. The public systems mostly close this loop with multimodal foundation models, yet no source found here provides a rigorous quantitative benchmark for garment accuracy or success rate. The impressive 2026 demos should therefore be regarded as qualitative demonstrations, not controlled evaluations. citeturn993130reddit6turn993130search4

Likewise, there is very little credible measurement of **time or cost savings**. Reddit commenters discuss token usage and iteration counts, but no public study located in this research compares agent-driven MD construction with skilled manual construction across a standardized garment set. Claims such as "one reference to garment" show feasibility, not average productivity. citeturn993130reddit5turn993130reddit6

Manufacturing correctness is another open question. MD's AI Pattern Drafter produces editable parametric patterns, but its feature documentation does not establish that arbitrary AI-drafted garments satisfy professional grading, seam allowance, production or fit standards. The current limited garment categories and default-avatar-only matching reinforce the interpretation that it is primarily a rapid starting point. citeturn954155search1

CLO's MCP ecosystem hints at what a deeper garment agent could become—measurement-aware blocks, DXF/PDF outputs, named edges, pattern geometry, sewing, graphics and simulation—but MD lacks several CLO-specific production functions by design. Any project that depends on grading, tech-pack operations or CLO colorways should target CLO directly rather than assuming MD parity. citeturn240621search9turn799406search5

Public evidence from Discord and Facebook is weak. Official YouTube descriptions reference CLO/MD Discord communities, but this research did not treat private, login-gated or non-indexed discussions as evidence. No claims here are based on inaccessible private Discord or Facebook content. citeturn715017youtube9turn738969youtube4

## Recommended high-signal starting points

For someone experimenting today, the best route is to begin with **MD's native Python API rather than GUI automation**. Install a current MD version with the Python Editor/plug-in infrastructure, manually verify a tiny script that reads pattern state and performs a deterministic export, then add an MCP bridge such as Laboon2501's implementation. Only after those operations work should an LLM be allowed to create or modify garments. citeturn864417search3turn240621search0

The first useful agent prototype should be deliberately narrow: "inspect current garment → create/modify a small set of pattern pieces → sew known edges → run bounded simulation → capture snapshots → save checkpoint." This is much more likely to work than a general "recreate any outfit from an image" prompt, and it mirrors the constrained design of the safer DCC-MCP adapter. citeturn715017search3turn715017search6

For visual-reference recreation, use a **hybrid agent**. Let a multimodal model reason from the reference, let Python create geometry/seams/material settings, capture MD snapshots after each milestone, and use computer control only when an operation is missing from the API. The 2026 Astra demonstrations provide the strongest public evidence that this architecture can produce genuinely editable MD garments. citeturn993130search4turn993130reddit6

For game or cinematic work, choose the output pipeline early. For baked simulations, Alembic is straightforward; for static assets, OBJ/FBX remain practical; for realtime Unreal cloth, use the documented MD/UE USD workflow and match the exact supported MD/UE versions. Do not automate a UE pipeline without version checks and simulation preflight validation. citeturn954155search5turn105122search0turn715017youtube9

For fashion-style rapid prototyping, evaluate **AI Pattern Drafter before building your own pattern-generation model**. If the garment falls inside its supported categories, its parametric output is more useful than an AI-generated polygon mesh because the result remains editable as garment construction. For unsupported garment types or real manufacturing requirements, retain a human patternmaker in the loop. citeturn954155search1

For production-grade automation, wrap raw API calls in domain tools with strong validation: pattern IDs rather than visual clicks, explicit units, seam-length checks, file-path constraints, checkpointing, bounded simulation and output verification. The difference between a compelling demo and a dependable pipeline is less about which LLM is used than about how tightly the DCC operations are constrained and verified. This conclusion is supported by the architecture of the more safety-conscious MCP implementations and by the failure modes reported in downstream pipelines. citeturn715017search6turn240621search8turn105122search4turn105122search5

## Sources

- **Marvelous Designer API documentation** — current Python API landing page and module reference; primary source for the MD automation surface. citeturn864417search1turn864417search7
- **Marvelous Designer API changelog** — particularly important for MD 2026.1 additions, removed CLO-only functions and deprecated APIs. citeturn799406search5
- **Marvelous Designer Python API usage** — official Python Editor and script-opening instructions. citeturn864417search3
- **Marvelous Designer Plug-in Management** — official `.py` plug-in registration instructions. citeturn240621search13
- **Marvelous Designer GUI API documentation** — documents the forthcoming embedded UI API and its absence from MD 2026.1. citeturn799406search6
- **Marvelous Designer Python Editor 2.0, 2026.2** — current script-list/editor improvements released December 16, 2026. citeturn864417search5
- **Marvelous Designer AI Studio activation/features** — official overview of AI Texture, Graphic, Pose and Pattern features. citeturn715017search4
- **Marvelous Designer Pattern Drafter / AI Pattern Drafter** — official 2025.1–2026.1 documentation. citeturn954155search1turn954155search6
- **Marvelous Designer AI Pose Generator** — official 2025.1 Beta documentation. citeturn954155search2
- **Marvelous Designer USD file compatibility** — official details on materials, garment animation, simulation data and USD import/export. citeturn954155search4
- **Marvelous Designer USD Garment Simulation Data** — official Unreal-oriented USD simulation export documentation. citeturn954155search3
- **Marvelous Designer Alembic Import/Export** — official cache/animation interchange documentation. citeturn954155search5
- **Marvelous Designer → MetaHuman USD integration** — official MD/Unreal compatibility matrix. citeturn105122search0
- **Marvelous Designer Unreal workflow / LiveSync** — official discussion of LiveSync versus USD Chaos Cloth workflows. citeturn105122search2
- **Marvelous Designer USD to UE Chaos Cloth video**, June 25, 2024 — official step-by-step tutorial. citeturn715017youtube9
- **Marvelous Designer Retopology documentation** — official manual retopology workflow. citeturn105122search3
- **Laboon2501/MarvelousDesigner-MCP** — public MCP bridge for Claude/Codex-compatible agents and MD 2026. citeturn240621search0
- **ysk424/marvelous-designer-mcp** — Python-editor/TCP/MCP implementation with documented GUI-thread limitation. citeturn993130search1
- **dcc-mcp/dcc-mcp-marvelous-designer** — typed, constrained MD adapter; useful architecture reference with explicit verification caveat. citeturn715017search6turn240621search2
- **Ubani-Studio/clo3d-mcp** — adjacent CLO MCP implementation for patterns, fabrics, simulation and export. citeturn240621search7turn105122search9
- **ttiimmaacc/mcp-for-clo3d** — live-tested CLO 2025.2 MCP project with detailed API limitations and UI-automation workarounds. citeturn240621search8turn105122search10
- **adriendelmas/clo3d-mcp-extended** — expanded CLO agent toolset, tested on CLO 2025.2.236. citeturn240621search9
- **CLO Companion** — experimental Ollama/FastAPI natural-language garment companion using CLO scripting. citeturn240621search10
- **CLO API/SDK Guide** — official versioned CLO SDK documentation; relevant for distinguishing CLO from MD. citeturn864417search8
- **CLO Python Script documentation** — official scripting workflow and AI-assisted code-generation reference. citeturn864417search9
- **CLO Pattern Drafter 2025 tutorial**, May 2, 2025 — official Sketch-to-Pattern demonstration. citeturn738969youtube4
- **Hirokazu Yokohara public Astra + MD experiment**, September 2026 — creator commentary on pattern-based maid-outfit automation and repeated correction requirements. citeturn993130search0
- **Reddit discussion of Yokohara's MCP/Astra test**, September 12, 2026 — community commentary, iteration experiences and cost concerns. citeturn993130reddit5
- **Single-reference Astra + MD garment recreation discussion**, September 16, 2026 — evidence of Python API + computer-control hybrid workflow. citeturn993130reddit6
- **Creator-side description of Astra + MD Python/computer use** — clarifies that the demonstrated setup used MD-side scripts plus computer control rather than a permanently resident MCP service. citeturn993130search4
- **CLO user real-garment workflow**, March 24, 2025 — ChatGPT as patternmaking tutor, DAZ avatars, CLO patterns and Substance texturing. citeturn417821reddit3
- **CLO AI design-workflow discussion**, October 2025 — reports significant manual time still required for AI-assisted visual ideation. citeturn417821reddit4
- **CLO autofit discussion**, August 2025 — user warning that fitting can distort patterns rather than obey classical patternmaking rules. citeturn417821reddit8
- **Unreal modular-clothing discussion**, January 2024 — practitioner commentary on MD sewing effort and game-asset production economics. citeturn417821reddit7
- **Marvelous Designer → Unreal Reddit discussion**, May 2024 — Alembic and early USD/Chaos Cloth guidance. citeturn417821reddit5
- **Unreal Chaos Cloth suspended-simulation thread**, September 2024 — resolved by enabling `p.ClothPhysics`. citeturn105122search4
- **Unreal seam-detachment thread**, July 2024 — resolved by unfreezing MD garments before export. citeturn105122search5
- **Unreal USD material mismatch thread**, December 2024–March 2025 — illustrates MD/UE version/material brittleness. citeturn105122search6
- **Blender Artists MD-retopology discussion** — limitations around preserving UVs and baked simulation while reducing topology. citeturn105122search8
- **Blender Artists RetopoFlow/MD mesh issue**, April 2026 — recent example of downstream MD mesh friction. citeturn105122search7
- **Reddit VFX retopology discussion**, January 2024 — user reports that clean automatic animation-ready topology remains unresolved. citeturn417821reddit9
- **Marvelous Designer community API export issue** — example where API behavior did not match documented dialog-free export expectations. citeturn799406search7
- **Marvelous Designer licensing/plans** — current plan and platform context as of December 2026. citeturn799406search2turn799406search3