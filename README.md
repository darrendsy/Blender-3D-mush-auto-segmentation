# 3D Mesh Auto Segmentation

Blender add-on for spectral clustering mesh segmentation
with automatic cluster detection via eigengap heuristic.

Forked from and inspired by [kugelrund/mesh_segmentation](https://github.com/kugelrund/mesh_segmentation).

## Requirements

- Blender 5.0+
- SciPy (not bundled with Blender)

## Installation

1. **Install SciPy** — open Blender's Scripting workspace and run:

```python
import subprocess, sys
subprocess.check_call([sys.executable, "-m", "pip", "install", "scipy"])
```

2. **Install add-on** — Edit → Preferences → Add-ons → Install...
3. Select the .zip file
4. Enable "3D Mesh Auto Segmentation"

## Usage

1. Select a mesh, enter Edit Mode
2. Open the side panel (N) → AutoSeg tab
3. Adjust parameters and click "Segment Mesh"

## Parameters

| Parameter | Default | Description |
|---|---|---|
| Action | assignMaterials | What to do with segments |
| k | 2 | Number of clusters (Fixed mode) |
| k method | Fixed | Fixed or Auto (eigengap) |
| Max clusters | 10 | Upper bound for auto detection |
| Delta | 0.03 | Geodesic vs angular distance weight |
| Eta | 0.15 | Convex vs concave penalty weight |
| EV method | sparse | Eigen decomposition method |
| k-means init | Liu & Zhang | k-means initialization |

## Examples

| Mesh | Result |
|---|---|
| Monkey Head | ![](examples/monkeyhead.png) |

## Algorithm

Spectral clustering on the dual graph of the mesh.
Based on "Segmentation of 3D Meshes through Spectral Clustering"
by Rong Liu and Hao Zhang (DOI: 10.1109/PCCGA.2004.1348360).

## License

MIT - see [LICENSE](LICENSE)
