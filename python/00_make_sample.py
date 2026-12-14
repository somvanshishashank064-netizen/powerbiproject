"""Take a reproducible random sample of REAL rows from the Lending Club accepted-loans file.
Usage: python python/00_make_sample.py path/to/accepted_2007_to_2018Q4.csv.gz
The source file is only read, never changed."""
import sys
from pathlib import Path
import pandas as pd

TARGET_ROWS = 30_000
APPROX_TOTAL_ROWS = 2_260_000  # used only to pick the sampling fraction
OUT = Path("data/raw/loan_data.csv")

if len(sys.argv) != 2:
    sys.exit(__doc__)
if OUT.exists():
    sys.exit(f"{OUT} already exists. Not overwriting it.")

fraction = TARGET_ROWS / APPROX_TOTAL_ROWS
parts = []
# dtype=str and keep_default_na=False keep every value exactly as written in the source
chunks = pd.read_csv(sys.argv[1], dtype=str, keep_default_na=False, chunksize=100_000)
for i, chunk in enumerate(chunks):
    parts.append(chunk.sample(frac=fraction, random_state=42 + i))

sample = pd.concat(parts)
OUT.parent.mkdir(parents=True, exist_ok=True)
sample.to_csv(OUT, index=False)
print(f"Saved {len(sample):,} rows x {sample.shape[1]} columns to {OUT}")
print(f"Size: {OUT.stat().st_size / 1e6:.1f} MB")
