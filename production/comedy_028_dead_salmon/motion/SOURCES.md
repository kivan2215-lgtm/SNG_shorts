# Dead salmon – original motion graphics

All scanner geometry, salmon geometry, skin pigments, folded-paper trophy and volume graphics in this directory were made for this production. The sectional scanner and its windings are explanatory models. They do not reconstruct the specific scanner or the specimen position in the laboratory. The original prize sculpture is a visual reference to the 2012 Ig Nobel Prize in Neuroscience.

In the authors’ 2009 poster the search volume contained 8,064 voxels. Sixteen voxel-level values were above their original uncorrected threshold. Neighboring voxels can make a cluster. No voxels survived correction for multiple comparisons in these data. The short’s colored grid is a conceptual visualization. Its relative positions, colors, and number of drawn cells do not reproduce the original scan or statistical map. The same illustrated slice and highlight persist from the uncorrected to the corrected view. Statistical correction changes the conclusion drawn from the same measurements. No new scan is implied.

- [Research references, poster, paper and archive rights](../archive/SOURCES.md)
- [2012 Ig Nobel winners, prize organizers](https://improbable.com/ig/winners/#ig2012)

## Implementation

From the episode directory, import `frame` from `motion`. Arguments are the key, a normalized 0–1 scene time and a Russian-language boolean. The result is a 720×1280 RGB PIL image. The six keys are `scan`, `voxels`, `signal` (pre-correction), `correction`, `null` (post-correction), and `prize`.

`scanner_scene.py` and `award_scene.py` rebuild original physical plates in Blender. `finish_plates.py` applies edge-preserving noise cleanup to these plates. The grid and its projected cell fields are drawn by `lattice.py`. Lighting and occlusion for the scanner are in `__init__.py`. `test_frames.py` renders early, middle and ending frames in each language, producing the two contact sheets and the subtitle-band movement report. The render has a static camera; animation is concentrated in the specimen carrier, the hollow voxel grid, its significance markings and the light traveling over the folded paper.
