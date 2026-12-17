# GRIN2D microglia and astrocyte image analysis

Fiji (ImageJ) script used to quantify Iba1, CD68 and GFAP immunofluorescence in the
dentate gyrus for Galber D, et al. Cholesterol 24-hydroxylase inhibition ameliorates
neurodevelopmental phenotypes in GRIN2D encephalopathy. Molecular Psychiatry (in revision).

## Files
- `Iba1_GFAP_CD68_analysis.py`: the file to run in Fiji. Fiji cannot run scripts longer
  than 100,000 characters directly, so the code is stored compressed inside it.
- `Iba1_GFAP_CD68_analysis_source.py`: the same code in readable form.

## What it does
For each image, the script:
- **CD68:** applies rolling-ball background subtraction (radius 50 px) and a fixed
  threshold (20), then measures % area, mean intensity and integrated density of
  above-threshold pixels over the whole field.
- **Iba1:** measures % area and integrated density above threshold (40) over the whole
  field, and counts Iba1⁺ cell bodies. Cells are suggested automatically and then
  checked and corrected by the user. Counts are expressed as cells/mm².
- **GFAP:** applies background subtraction and a threshold (30), then measures integrated
  density in fixed-size boxes (100 × 200 px, two boxes per region) placed by the user
  in two regions (hilus and molecular layer in this study).

All settings (thresholds, box size, region names) can be changed in the start-up dialog.
Images can be reviewed after each step, and slices with artefacts can be excluded.
Progress is saved, so an analysis can be stopped and resumed.

## Requirements
- Fiji (ImageJ) with Bio-Formats, to open Imaris (.ims) files
- Script language: Python (Jython), run from Fiji's script editor

## Input
Imaris (.ims) files only; other image formats are not detected. Images should be in a
folder with one sub-folder per mouse, named by mouse ID.

## Output
An Excel file with per-slice and per-mouse results, a list of excluded images, and a
progress file used to resume the analysis.

## Usage
Open `Iba1_GFAP_CD68_analysis.py` in Fiji (File > Open), click **Run**, choose the
image and results folders, and follow the on-screen prompts.

## Citation
Galber D, Da'adoosh B, Gal R, Farhat S, Yam M, Quinn S, Peled E, Nassir J, Dascal N,
Brandis A, Levinson E, Hausman Kedem M, Fattal-Valevski A, Giladi M, Haitin Y,
Avraham KB, Rubinstein M. Cholesterol 24-hydroxylase inhibition ameliorates
neurodevelopmental phenotypes in GRIN2D encephalopathy. Molecular Psychiatry (in revision).
