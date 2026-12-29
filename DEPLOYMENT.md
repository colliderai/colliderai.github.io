# Publish the revised Poseidon-T transfer-learning manuscript

This revision reframes the research around **Transfer Learning of Poseidon-T for Relativistic Nuclear Hydrodynamics**. The original measured results, data and archived field map are preserved. The paper now contains eight pages and six figures, including a new conceptual transfer-learning workflow (not experimental results).

## Update colliderai.github.io

1. Extract this ZIP into the root of your local `colliderai.github.io` repository, not a nested subfolder.
2. Allow replacement of matching files. Do not remove the repository's `.git/` folder or unrelated project files. The existing README.md is not included or overwritten.
3. The extracted files should appear directly at the root:

```text
.nojekyll
index.html
paper.pdf
DEPLOYMENT.md
figures/
data/
source/
```

4. In Git Bash, check and commit the revised files:

```bash
git status
git add index.html paper.pdf DEPLOYMENT.md .nojekyll figures/ data/ source/
git commit -m "Reframe research around Poseidon-T transfer learning"
git push origin main
```

5. Wait for the new Pages deployment to complete in the repository's Actions tab. Refresh the site and PDF.

Expected URLs after successful deployment:

- https://colliderai.github.io/
- https://colliderai.github.io/paper.pdf

The ZIP contains a static HTML site and a PDF. No web build, React installation, server or custom domain is required. GitHub Pages must be configured to publish `main` from `/ (root)`.

## Reproducibility

The `data/` directory contains the previously supplied benchmark CSVs, training histories and manifests. `source/replot.py` regenerates the four data plots and conceptual transfer-workflow schematic; the original historical E03 spatial field map is preserved as a PNG.

With Python dependencies from `source/requirements.txt` and DejaVu fonts available at the configured path in `source/build_paper.py`:

```bash
python source/replot.py
python source/build_paper.py
```

This builds the web page, PDF and editable Markdown manuscript. The original training notebook, raw event fields, checkpoints, and full E04 manifests are not bundled.

## Manuscript status

This is a preliminary research manuscript, not peer reviewed. The research demonstrates that the transferred checkpoint can be successfully fine-tuned for the selected nuclear-hydrodynamics mapping; a randomly initialized Poseidon-T control is required to quantify specifically the value of pretraining. The historical FNO uses a smaller training budget (186 vs 5,000 events). Both reported subsets are previously evaluated development subsets. Actual authorship and affiliations must be verified before submission.
