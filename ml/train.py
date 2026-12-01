"""Train and export the FastAI task priority text classification model."""

import argparse
import json
from pathlib import Path

import pandas as pd
import torch
from fastai.text.all import (
    AWD_LSTM,
    TextDataLoaders,
    accuracy,
    awd_lstm_clas_config,
    text_classifier_learner,
)
from sklearn.model_selection import train_test_split

from ml.dataset.build_dataset import DATASET_PATH, build_synthetic_dataset, clean_text

MODEL_DIR = Path(__file__).resolve().parent / "models"
DEFAULT_MODEL_PATH = MODEL_DIR / "priority_model.pkl"
SPLIT_PATH = MODEL_DIR / "dataset_split.csv"
METADATA_PATH = MODEL_DIR / "model_metadata.json"


def train_priority_model(
    dataset_path: Path = DATASET_PATH,
    model_path: Path = DEFAULT_MODEL_PATH,
    epochs: int = 8,
    seed: int = 42,
) -> dict:
    """Train a compact FastAI AWD_LSTM text classifier and export the learner."""
    torch.set_num_threads(1)

    if not dataset_path.exists():
        df = build_synthetic_dataset(dataset_path)
    else:
        df = pd.read_csv(dataset_path)

    df["text"] = df["text"].astype(str).map(clean_text)
    df = df[df["text"].str.len() > 0].copy()

    train_df, valid_df = train_test_split(
        df,
        test_size=0.2,
        random_state=seed,
        stratify=df["priority"],
    )
    train_df = train_df.copy()
    valid_df = valid_df.copy()
    train_df["is_valid"] = False
    valid_df["is_valid"] = True
    combined_df = pd.concat([train_df, valid_df], ignore_index=True)

    model_path.parent.mkdir(parents=True, exist_ok=True)
    combined_df.to_csv(SPLIT_PATH, index=False)

    dls = TextDataLoaders.from_df(
        combined_df,
        text_col="text",
        label_col="priority",
        valid_col="is_valid",
        bs=16,
        min_freq=1,
        seed=seed,
    )

    config = awd_lstm_clas_config.copy()
    config.update({"emb_sz": 64, "n_hid": 128, "n_layers": 1})

    learn = text_classifier_learner(
        dls,
        AWD_LSTM,
        pretrained=False,
        config=config,
        drop_mult=0.2,
        metrics=accuracy,
    )
    learn.fit_one_cycle(epochs, 1e-2)
    learn.export(model_path)

    val_loss, val_acc = learn.validate()
    metadata = {
        "model_name": "taskflow-fastai-priority-classifier",
        "model_version": "1.0.0",
        "dataset_type": "synthetic_demonstration",
        "framework": "fastai",
        "classes": [str(c) for c in dls.vocab[1]],
        "train_samples": int(len(train_df)),
        "validation_samples": int(len(valid_df)),
        "epochs": epochs,
        "validation_loss": round(float(val_loss), 4),
        "validation_accuracy": round(float(val_acc), 4),
    }
    METADATA_PATH.write_text(json.dumps(metadata, indent=2))
    return metadata


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train FastAI Task Priority Classifier")
    parser.add_argument("--epochs", type=int, default=8)
    args = parser.parse_args()
    result = train_priority_model(epochs=args.epochs)
    print(json.dumps(result, indent=2))
