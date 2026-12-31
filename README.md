# Bjorken-one — foundation model for nuclear hydrodynamics

Static research documentation for ColliderAI. Five pages, responsive layout, original styling, actual measured result graphics, and downloadable model-specific data.

## Publish to GitHub Pages

Extract the website ZIP into the root of the GitHub repository serving https://colliderai.github.io/. Upload all files and folders including `index.html`, `architecture.html`, `pilot.html`, `scale.html`, `roadmap.html`, `styles.css`, `assets/`, `data/` and `.nojekyll`. Do not upload the containing ZIP as the website. Use Settings → Pages → Deploy from a branch → main → / (root), or retain the repository’s existing Pages configuration if already running. All internal links are relative and no server or build tool is required.

## Research evidence

- The archived pilot notebook records 186 training events, not 156; 256 events total.
- Scale results are extracted from the supplied Experiment 07 result archive, filtered to Bjorken-one and the numerical MUSIC reference.
- All diagrams/plots are based on recorded metrics or genuine saved prediction arrays. Pilot numerical arrays and full learning curves were not present in the supplied notebook outputs and are not fabricated.
- Medium and Large parameter counts are calculated design targets. GPU and compute recommendations are planning assumptions, not measurements.
- This is a foundation-model research prototype. The present validation is restricted to one collision system and fixed time horizon; the independent 100-event holdout is not evaluated.

Dataset: https://doi.org/10.5281/zenodo.15750450
MUSIC: https://webhome.phy.duke.edu/~jp401/music_manual/hydro.html
