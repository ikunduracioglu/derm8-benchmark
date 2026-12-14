# A Leakage-Controlled Multi-Dataset Benchmark for Eight-Class Dermoscopic Skin Lesion Classification

This repository provides the metadata that defines the benchmark described in the accompanying manuscript:
harmonized eight-class labels, duplicate status, and fixed patient-level train/validation/test partitions for six
public dermoscopic datasets. **No images are redistributed**; the images must be obtained from the original providers.

| Role | Datasets |
|---|---|
| Development (within-dataset, LODO, pooled) | ISIC2019, DERM12345, MILK10K, DERM7PT |
| External test only | HIBA, MCRSL |

## Repository contents

```text
derm8-benchmark/
├── CSV/                        metadata, one file per dataset
│   ├── ISIC2019_metadata.csv
│   ├── DERM12345_metadata.csv
│   ├── MILK10K_metadata.csv
│   ├── DERM7PT_metadata.csv
│   ├── HIBA_metadata_alltest.csv
│   └── MCRSL_metadata_alltest.csv
├── configs/
│   └── P1_experiments.json     experiment definitions (LODO and pooled settings)
├── scripts/
│   └── check_leakage.py        leakage checks on the partitions (no training required)
├── LICENSE                     code license (MIT)
├── LICENSE-DATA                metadata license (CC BY-NC 4.0)
└── CITATION.cff
```

## Unified eight-class taxonomy

| Label | Description |
|---|---|
| `MEL` | Melanoma |
| `NV_BEN` | Benign nevus / benign melanocytic lesion |
| `BCC` | Basal cell carcinoma |
| `AKIEC` | Actinic keratosis / intraepithelial carcinoma |
| `BKL` | Benign keratosis |
| `DF` | Dermatofibroma |
| `VASC` | Vascular lesion |
| `SCC` | Squamous cell carcinoma |

Source labels without a compatible target class are marked `OUT` and are not forced into another class. The original
label of every record is kept in `original_diagnosis`.

## Benchmark statistics (dermoscopic images)

| Dataset | Train | Val | Test | Eligible | OUT | Duplicate-in |
|---|---:|---:|---:|---:|---:|---:|
| DERM12345 | 8,436 | 1,965 | 1,783 | 12,184 | 95 | 66 |
| DERM7PT | 694 | 145 | 144 | 983 | 28 | 0 |
| ISIC2019 | 21,381 | 3,813 | 6,190 | 31,384 | 2,079 | 106 |
| MILK10K | 3,396 | 697 | 718 | 4,811 | 426 | 3 |
| HIBA (external) | — | — | 1,268 | 1,268 | 1 | 1 |
| MCRSL (external) | — | — | 1,053 | 1,053 | 30 | 269 |
| **Total** | | | | **51,683** | | |

Class distribution of the eligible images:

| Dataset | MEL | NV_BEN | BCC | AKIEC | BKL | DF | VASC | SCC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| DERM12345 | 396 | 9,916 | 411 | 55 | 694 | 178 | 234 | 300 |
| DERM7PT | 249 | 575 | 42 | 0 | 68 | 20 | 29 | 0 |
| ISIC2019 | 5,817 | 15,312 | 4,282 | 1,231 | 3,262 | 330 | 357 | 793 |
| MILK10K | 450 | 741 | 2,515 | 123 | 405 | 52 | 34 | 491 |
| HIBA | 194 | 548 | 228 | 46 | 61 | 39 | 41 | 111 |
| MCRSL | 32 | 406 | 173 | 58 | 338 | 9 | 18 | 19 |

## How the partitions were built

1. **Label harmonization.** Source labels were mapped to the eight classes above.
2. **Duplicate screening.** Perceptual hashes (pHash) were computed for all images. For every group of identical pHash
   values one image was kept; the others were marked `Duplicate-in` (same dataset) or `OUT` (another dataset).
   Only identical hashes were treated as duplicates (no Hamming-distance threshold).
3. **Patient-level partitioning.** All images of the same patient were assigned to a single partition. For datasets
   that provide lesion but not patient identifiers (ISIC2019, MILK10K), the lesion identifier was used. Records without
   either identifier were treated as independent units. Target proportions were about 70/15/15.
4. **ISIC2019.** The original challenge test set was kept as the test partition; 15% of the original training set,
   grouped by lesion identifier, was used for validation.
5. **External datasets.** All eligible dermoscopic images of HIBA and MCRSL are assigned to `test`.

No patient, lesion, or pHash value is shared between the training, validation, and test partitions of any dataset
(this can be verified with `scripts/check_leakage.py`).

## Metadata fields

| Field | Description |
|---|---|
| `master_id` | Unique record identifier within the benchmark |
| `dataset_source` | Source dataset |
| `original_id` | Image identifier in the source dataset |
| `patient_id` | Patient identifier (when available); primary grouping key |
| `lesion_id` | Lesion identifier (when available); grouping key when no patient identifier exists |
| `super_class_binary` | Benign / malignant grouping (when defined) |
| `harmonized_multiclass` | Eight-class target label |
| `age`, `sex`, `anatom_site` | Clinical metadata (when available) |
| `original_diagnosis` | Diagnostic label of the source dataset |
| `diagnosis_confirm` | Diagnostic confirmation information (when available) |
| `file_path` | Image path relative to the root of the extracted source dataset |
| `image_type` | `dermoscopic` or `clinical`; the benchmark uses dermoscopic images only |
| `lesion_diameter_max_mm` | Maximum lesion diameter (when available) |
| `sha256` | SHA-256 hash of the image file |
| `phash` | Perceptual hash used for duplicate screening |
| `split` | `train`, `val`, `test`, `OUT`, or `Duplicate-in` |
| `split_preliminary` | DERM12345 only: partition assignment before the patient-level repair, kept for traceability |

## Usage

1. Download each dataset from its original provider and extract it without changing its folder structure.
2. Resolve each image as `<dataset_root>/<file_path>`.
3. Use only dermoscopic records with `split` in `train`, `val`, or `test`; never use `OUT` or `Duplicate-in` records.

```python
import pandas as pd

df = pd.read_csv("CSV/DERM12345_metadata.csv")
df = df[df["image_type"] == "dermoscopic"]
train = df[df["split"] == "train"]
val = df[df["split"] == "val"]
test = df[df["split"] == "test"]
y = test["harmonized_multiclass"]
```

`configs/P1_experiments.json` lists which datasets supply the training, validation, and test records in each
leave-one-dataset-out (LODO) experiment and in the pooled experiment (with HIBA and MCRSL as external test sets).

## Leakage check

```bash
pip install pandas scikit-learn
python scripts/check_leakage.py CSV/
```

The script reports (1) the number of evaluation images that share a patient, lesion, or pHash value with the training
partition in the benchmark partitions, and (2) the share of evaluation images that would be leaked by a class-stratified
image-level random split, averaged over five seeds.

## License

- Code (`scripts/`, `configs/`): MIT License (see `LICENSE`).
- Metadata (`CSV/`): Creative Commons Attribution-NonCommercial 4.0 (see `LICENSE-DATA`), because several source
  datasets are distributed for non-commercial use.
- The images are not part of this repository and remain subject to the terms of their original providers.

## Citation

If you use this benchmark, please cite the accompanying article (citation details will be added upon publication)
and the original datasets. See `CITATION.cff`.
