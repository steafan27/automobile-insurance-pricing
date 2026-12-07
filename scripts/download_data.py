from pathlib import Path
from sklearn.datasets import fetch_openml

# Locate the project directory
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Create the raw data directory
RAW_DIR = PROJECT_ROOT / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

# OpenML dataset identifiers
datasets = {
    41214: "freMTPL2freq",
    41215: "freMTPL2sev",
}

for data_id, dataset_name in datasets.items():

    print(f"Downloading {dataset_name}...")

    dataset = fetch_openml(
        data_id=data_id,
        as_frame=True,
        target_column=None
    )

    df = dataset.data

    output_path = RAW_DIR / f"{dataset_name}.csv"

    df.to_csv(output_path, index=False)

    print(f"Saved: {output_path}")
    print(f"Dimensions: {df.shape}")

print("Dataset downloads complete.")