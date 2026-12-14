"""Leakage checks for the benchmark metadata (no model training required).

For every dataset CSV in the given folder, the script reports:
  1. leakage in the benchmark partitions: evaluation (val/test) images that share a
     grouping identifier or an identical pHash value with an image in the training partition;
  2. the leakage that a class-stratified image-level random split would introduce
     (70/30 train/evaluation; ISIC2019: original training pool, 85/15), over five seeds.

Grouping identifier: patient_id; lesion_id when no patient_id is available;
otherwise each image is treated as an independent unit.

Usage:
    python scripts/check_leakage.py CSV/
Requirements: pandas, scikit-learn
"""
import glob
import os
import sys

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

ELIGIBLE = ['train', 'val', 'test']
SEEDS = range(5)


def load(folder):
    data = {}
    for path in sorted(glob.glob(os.path.join(folder, '*.csv'))):
        d = pd.read_csv(path, low_memory=False)
        d = d[d['image_type'] == 'dermoscopic'].copy()
        g = d['patient_id'].where(d['patient_id'].notna(), d['lesion_id'])
        d['group'] = g.where(g.notna(), 'IMG_' + d['master_id'].astype(str))
        data[str(d['dataset_source'].iloc[0])] = d
    return data


def leaked(train, evaluation):
    return evaluation['group'].isin(set(train['group'])) | evaluation['phash'].isin(set(train['phash']))


def main(folder):
    rows = []
    for name, d in load(folder).items():
        e = d[d['split'].isin(ELIGIBLE)]
        base = e[e['split'].isin(['train', 'val'])] if name == 'ISIC2019' else e  # ISIC2019: training pool
        sizes = base['group'].value_counts()
        multi = sizes[sizes > 1].sum() / len(base) * 100

        train = e[e['split'] == 'train']
        if len(train):
            actual = int(leaked(train, e[e['split'] != 'train']).sum())
            pool = d[d['split'].isin(['train', 'val', 'Duplicate-in'])] if name == 'ISIC2019' \
                else d[d['split'].isin(ELIGIBLE + ['Duplicate-in'])]
        else:  # external test sets: all eligible records are test
            actual = None
            pool = d[d['split'].isin(['test', 'Duplicate-in'])]

        sim = []
        for seed in SEEDS:
            size = 0.15 if name == 'ISIC2019' else 0.30
            tr, ev = train_test_split(pool, test_size=size, stratify=pool['harmonized_multiclass'],
                                      random_state=seed)
            sim.append(leaked(tr, ev).mean() * 100)
        rows.append({
            'dataset': name,
            'eligible_images': len(e),
            'multi_image_groups_%': round(multi, 1),
            'leaked_benchmark_partitions': 'n/a (external)' if actual is None else actual,
            'leaked_image_level_split_%': f'{np.mean(sim):.1f} ({min(sim):.1f}-{max(sim):.1f})',
        })
    print(pd.DataFrame(rows).to_string(index=False))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'CSV')
