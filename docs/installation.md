# Installation and local viewing

This guide opens the committed Faux Cap space in the existing OI viewer with FormaRust owning scene state. The globe application is still planned. The native CAD assets are already included, so viewing them does not require regenerating CAD or configuring an AI provider.

## Contents

- [Prerequisites](#prerequisites)
- [Install the pinned components](#install-the-pinned-components)
- [Start the scene service](#start-the-scene-service)
- [Load and save the space](#load-and-save-the-space)
- [Start the viewer](#start-the-viewer)
- [Restart and reopen](#restart-and-reopen)
- [Optional CAD authoring](#optional-cad-authoring)
- [Troubleshooting](#troubleshooting)

## Prerequisites

These commands target Linux or Ubuntu in WSL2, using Bash. The preview was verified on Linux; native Windows installation is not covered by these commands.

| Requirement | Version / purpose |
| --- | --- |
| Git | Clone this project and pinned dependencies |
| Python | 3.11+; 3.12 used for the preview |
| Rust and Cargo | Stable Rust toolchain; compile the native service |
| C/C++ build tools | Standard Rust build prerequisites (`build-essential` on Ubuntu) |
| Node.js and npm | Node.js 22.16.0 or newer; install and run the OI viewer |
| Browser | WebGL-capable browser |

Check your existing tools:

```bash
git --version
python3 --version
cargo --version
node --version
npm --version
```

For missing tools, use the official [Python downloads](https://www.python.org/downloads/), [Rust installation](https://www.rust-lang.org/tools/install), and [Node.js downloads](https://nodejs.org/en/download). On Ubuntu/WSL2, install base build and Python environment support with:

```bash
sudo apt update
sudo apt install -y git build-essential python3 python3-venv python3-pip
```

Verify the Python and Node versions against the table; Ubuntu's default packages vary by distribution release.

## Install the pinned components

The color preview requires both OI's merged color fix and the companion native color contract. A published package version alone is not the reproduction target.

| Component | Pinned source revision |
| --- | --- |
| OpenIndustries | `0ce1e31da3ccb91499a1c828ed87f2508f14faa5` — includes merged PR #155 |
| FormaRust | `981f7fa4a02f8faeac1b64bbf5e85acc7163caed` — PR #45 color support |

Clone the project, then run the following from its root:

```bash
git clone https://github.com/isayahc/openai-hackday.git
cd openai-hackday

python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip

mkdir -p .deps
git clone https://github.com/Mapped-Assembly/FormaRust.git .deps/FormaRust
git -C .deps/FormaRust fetch origin refs/pull/45/head
git -C .deps/FormaRust checkout --detach 981f7fa4a02f8faeac1b64bbf5e85acc7163caed
.venv/bin/python -m pip install ./.deps/FormaRust/python
cargo build --locked --manifest-path .deps/FormaRust/Cargo.toml -p forma-service

git clone https://github.com/Mapped-Assembly/OpenIndustries.git .deps/OpenIndustries
git -C .deps/OpenIndustries checkout --detach 0ce1e31da3ccb91499a1c828ed87f2508f14faa5
npm --prefix .deps/OpenIndustries ci
```

Keep the entire `spaces/faux-cap/v1/forma-workspace` directory. The native service verifies the asset manifests and their STEP/STL/source files; copying only the preview image or STL files is insufficient.

Validate the scene:

```bash
.deps/FormaRust/target/debug/forma-service validate < spaces/faux-cap/v1/scene.json
```

Successful validation prints the native snapshot and exits with code zero. It checks the scene contract; it does not prove hydraulic, structural, or crop performance.

## Start the scene service

**Terminal 1**, from the project root:

```bash
.deps/FormaRust/target/debug/forma-service serve \
  --port 8793 \
  --data-dir "$PWD/.local/scene-data" \
  --asset-workspace "$PWD/spaces/faux-cap/v1/forma-workspace" \
  --openforma-python "$PWD/.venv/bin/python" \
  --allow-origin http://127.0.0.1:5178
```

Wait for the readiness message containing `http://127.0.0.1:8793`.

This service version pairs `--asset-workspace` with `--openforma-python`. The interpreter is configured here so registered asset reads are available; the minimal installation above only supports viewing/editing existing scene placements. It does not install the optional CAD authoring dependencies. Do not submit **Generate asset** jobs until completing the optional authoring setup below.

## Load and save the space

**Terminal 2**, from the project root, with Terminal 1 still running:

```bash
.venv/bin/python - <<'PY'
import json
from pathlib import Path
from forma_client import Client

client = Client("http://127.0.0.1:8793")
scene = json.loads(Path("spaces/faux-cap/v1/scene.json").read_text())
client.load_snapshot(scene)
client.save(scene["id"], scene["revision"])
print("Loaded and saved:", scene["id"])
PY
```

The client performs the service identity handshake. Loading is create-only; do not rerun this against an already loaded scene or use it to overwrite local edits. Use the restart procedure for a saved scene.

## Start the viewer

In **Terminal 2**, after loading:

```bash
cd .deps/OpenIndustries
npm exec -- vite --host 127.0.0.1 --port 5178 --strictPort
```

Open:

[Open the Faux Cap space](http://127.0.0.1:5178/?runtime=rust&endpoint=http://127.0.0.1:8793&scene=faux-cap-growing-space-v1&connect=1)

Expected result:

- The viewer reports **Connected** and Rust scene revision **0** on first load.
- The tank is blue, growing medium brown, bed frames and windbreaks timber-toned, catchment shelter yellow, and nursery green.
- The scene contains 33 placed instances and 3 planning regions.
- **Edit mode** enables supported scene edits; **Save scene** persists them.

The display colors are illustrative choices, not verified material specifications. Case-study and system semantics are embedded in the scene and exported in `semantics.json`; this viewer does not yet expose the custom semantic fields in its inspector.

## Restart and reopen

Stop the viewer and service with Ctrl+C in their respective terminals. Restart the service with the same `--data-dir` and `--asset-workspace` paths, then reopen the saved scene from the project root:

```bash
.venv/bin/python - <<'PY'
from forma_client import Client

client = Client("http://127.0.0.1:8793")
client.open_saved("faux-cap-growing-space-v1")
print("Reopened saved scene")
PY
```

Restart the viewer and use the same link. Save edits before stopping; an unsaved edit is not guaranteed to survive restart.

## Optional CAD authoring

The committed geometry was authored using OpenForma. To submit new declarative generation jobs through this pinned service, install the adapter-compatible preview documented by FormaRust:

```bash
.venv/bin/python -m pip install \
  'https://github.com/Mapped-Assembly/OpenForma/archive/0763f588a5656934e459d5dfade1a55fa4875f22.zip' \
  'cadquery==2.8.0' 'cadquery-ocp==7.9.3.1.1'
```

This is the upstream adapter's pinned preview (`openforma==0.4.3+assetjobs.1`), not a general instruction to install the latest PyPI package. See the [pinned adapter documentation](https://github.com/Mapped-Assembly/FormaRust/blob/981f7fa4a02f8faeac1b64bbf5e85acc7163caed/docs/openforma-adapter.md). Native wheel availability depends on platform and Python version. This optional installation was not rerun for the color-preview update; viewing used the already committed and verified assets.

The supplied declarations are under `spaces/faux-cap/v1/declarations/`. New generation and edits must use the existing authoring/publication workflow and explicit asset version pins. Never overwrite an immutable `vN` directory.

## Troubleshooting

| Symptom | Action |
| --- | --- |
| Unknown `color_rgb` field | Use the pinned FormaRust revision above; an older service rejects the new field. |
| Everything is white | Confirm the pinned OI revision and load this repository's colored `scene.json`. Uncolored assets intentionally default to white. |
| Connection refused | Keep the scene service running and check its printed endpoint. |
| Origin rejected | Use `http://127.0.0.1:5178` exactly, matching `--allow-origin`; `localhost` is a different origin. |
| Port is in use | Choose other free ports and update the service arguments, allowed origin, client endpoint, and browser link consistently. `--port 0` lets FormaRust select a free service port. |
| Scene already exists | Connect to the loaded scene; after restarting, use `open_saved` for persisted state. |
| Asset missing or integrity failure | Restore the complete committed workspace; do not patch manifest hashes to conceal changed files. |
| Generate asset reports a dependency/version error | Complete the optional pinned authoring setup; the minimal viewer setup does not install CAD dependencies. |

## Water-budget evaluation

The [water-loop guide](../spaces/faux-cap/v1/water-loop/README.md#run-it) provides an independent analysis environment and commands for regenerating the calculation, running tests, and plotting the evidence.
