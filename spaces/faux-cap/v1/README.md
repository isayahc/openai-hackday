# Faux Cap growing space — v1

A static Forma concept layout for the [Faux Cap case study](../../../docs/case-study/README.md). Geometry was authored through OpenForma's declarative solid API and the native OpenCAD kernel, then loaded into FormaRust and displayed in the existing OpenIndustries viewer.

![Forma scene preview](preview.png)

## Layout

- Hypothetical 20 × 20 m plot; north is scene -Z, east is +X, vertical is +Y.
- Six open-bottom beds, each 1.2 × 4 m externally, with 1.1 × 3.9 m growing-medium interiors: **25.74 m² total inner growing area**.
- Twelve 3 m permeable windbreak modules on the south and east edges.
- Ground-supported tank with a foundation pad; **2,000 L usable storage** is a design assumption, not a rainfall sizing result.
- Four-post catchment shelter with a 12 m² roof footprint.
- Irrigation header, feed route, and three bed distribution routes.
- Supported nursery canopy and bench.
- A north entrance and central service corridor represented as planning regions.

Total: **10 native asset types, 33 placed instances, 3 planning regions, 5 semantic systems**.

## Files and ownership

| File | Purpose |
| --- | --- |
| `scene.json` | FormaRust native scene: authoritative placements, version pins, regions, and embedded case-study semantics |
| `semantics.json` | Readable export of the embedded semantic record; not an independent editable state |
| `declarations/*.json` | Declarative `forma.solid-asset/1` asset inputs |
| `forma-workspace/assets/<asset-id>/vN/` | Immutable OpenForma artifacts: native STEP, preview STL, feature tree, source declaration, generated compiler source, and hashed manifest |
| `validation.json` | Executed verification and explicit capability limits |
| `preview.png` | Screenshot from the existing OI viewer consuming the Rust scene and verified native asset previews |

Space design **v1** is independent of asset filesystem versions and Rust revision **0**. Assets are pinned explicitly; two growing assets have v1 provenance corrections while their original v0 artifacts are retained.

## Attached semantic context

The full record is embedded at:

`scene.source_oi.extensions.openai_hackday`

The existing Rust contract preserves opaque source extensions; it does not offer arbitrary top-level semantic fields. This project extension contains:

- Space identity, research location, coordinate orientation, and hypothetical-site status.
- Climate evidence, source URLs, unresolved rainfall disagreement, and unknown soil/pollution conditions.
- Five systems: water, protection, growing, nursery, and access.
- Each system's purpose, addressed issues, assumptions, unknowns, source IDs, metrics where defined, and component IDs.
- Each component's stable instance ID, system membership, purpose, and exact asset version.
- Proposed connections with explicit status, including unmodeled gutter/downpipe and tank fittings.
- Explicit false flags for hydraulic, wind-flow, structural-load, and crop-growth simulation.

Asset manifests additionally carry the author-time system context under `provenance.request`. Those immutable records are provenance snapshots. The embedded scene extension is the v1 semantic record; `semantics.json` is its exact export. Do not reconstruct placements from `source_oi`: native `instances` own placement.

The existing viewer renders the geometry but does not yet display this project-specific semantic extension in its inspector. A later UI can resolve a selected instance ID against `components` and `systems` without inferring purpose from geometry or names.

## Open the scene

Use the existing FormaRust service and Python client. Verified core commit: `981f7fa4a02f8faeac1b64bbf5e85acc7163caed`. The OpenForma authoring installation used commit `803b17c44053a99907ff77872208942d2ad5bbc4` with formacad 0.2.5.

From the repository root, validate with a built `forma-service`:

```bash
forma-service validate < spaces/faux-cap/v1/scene.json
```

For the native viewer, start the service with `--data-dir`, `--asset-workspace` pointing to this directory's `forma-workspace`, and `--allow-origin` matching the OI UI. The tested service requires an `--openforma-python` argument alongside `--asset-workspace`; loading these pre-authored assets does not submit authoring jobs. Authoring jobs additionally require the version supported by that service's adapter.

Load the snapshot using the installed client (replace the endpoint with the service's printed URL):

```python
import json
from pathlib import Path
from forma_client import Client

client = Client("http://127.0.0.1:8793")
scene = json.loads(Path("spaces/faux-cap/v1/scene.json").read_text())
client.load_snapshot(scene)
client.save(scene["id"], scene["revision"])
```

Then open the existing OI viewer with query parameters:

`?runtime=rust&endpoint=http://127.0.0.1:8793&scene=faux-cap-growing-space-v1&connect=1`

Loading is create-only. For a previously saved scene, use `client.open_saved(scene_id)` instead of loading over an existing scene. Keep the complete asset workspace beside the scene; STL files alone do not carry all semantic context or version integrity.

## What v1 does not establish

This is inspectable native CAD and a semantic design, not a functioning irrigation simulation or construction-ready installation. The tank has no detailed fittings; the roof has no designed drainage slope, gutter, or downpipe. Pipe solids show proposed routes, not specified bores, emitters, pressure, or flow. Windbreak footings and nursery anchoring are not engineered. Growing-medium properties and crops remain unspecified. Native geometry validity does not prove structural safety, physical performance, or agricultural yield.

Next: resolve the water source and rainfall series; design the collection fittings and hydraulic circuit; establish soil and crop requirements; then evaluate the system using supported models.

## Color preview update

The preview uses OpenIndustries main commit `0ce1e31` (merged PR #155) and FormaRust PR #45 commit `981f7fa`. The native service must support `assets[].color_rgb`. Colors are stored in the scene as linear RGB, with an sRGB hex palette in the semantic appearance record. Soil is brown, beds and windbreaks are timber-toned, the water tank is blue, the catchment shelter is ochre, and the nursery is green. These are illustrative appearance choices, not verified material specifications. Geometry and placement are unchanged.

## Water-loop evaluation

See [water-loop evidence](water-loop/README.md) for six declarative scenarios, native Forma network validation, and a daily water-budget calculation linked to this scene. The static geometry is unchanged. Water availability and delivery are conditional calculations; physical hydraulic performance, crop growth, and wind protection are not demonstrated.
