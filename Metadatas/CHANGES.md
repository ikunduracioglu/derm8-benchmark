# Changes from the preliminary metadata (Supplementary File S1, first submission)

## 1. DERM12345: patient-level repair of the partitions
- In the preliminary split, 88 of 1,597 patients had images in more than one partition
  (117 test and 188 validation images shared a patient with the training partition).
- These 88 patients were each reassigned, as a whole, to a single partition. The assignment
  was chosen to keep the class counts of every partition as close as possible to the
  preliminary split; 191 images changed partition. No patient now spans partitions.
- 3 remaining identical-pHash copies (same patient) were marked `Duplicate-in`.
- Column `split_preliminary` keeps the preliminary assignment for traceability.
- The official DERM12345 release split (train/test, 80/20) was not used in either version.

## 2. Benign entities removed from MEL
- DERM7PT `melanosis` and MILK10K `Mucosal melanotic macule` records were set to `OUT`
  (dermoscopic eligible images: DERM7PT 13, MILK10K 7).

## 3. Unchanged
- ISIC2019, HIBA, MCRSL.

## Resulting counts (dermoscopic, eligible)
| Dataset   | Usable | Train | Val   | Test  |
|-----------|--------|-------|-------|-------|
| DERM12345 | 12,184 | 8,436 | 1,965 | 1,783 |
| DERM7PT   | 983    | 694   | 145   | 144   |
| MILK10K   | 4,811  | 3,396 | 697   | 718   |
Total eligible images across the six datasets: 51,683 (previously 51,706).
