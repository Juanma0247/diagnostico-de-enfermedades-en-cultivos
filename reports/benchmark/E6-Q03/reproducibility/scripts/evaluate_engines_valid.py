
import argparse
import hashlib
import json
import os
import sys
import time

from pathlib import Path
from importlib.metadata import version

import numpy as np
import pandas as pd
import torch


def sha256_file(path):

    sha = hashlib.sha256()

    with open(path, "rb") as archivo:

        for bloque in iter(
            lambda: archivo.read(8 * 1024 * 1024),
            b""
        ):
            sha.update(bloque)

    return sha.hexdigest()


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument("--repo", required=True)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--model", required=True)

    parser.add_argument(
        "--kind",
        choices=["torch", "pte"],
        required=True
    )

    parser.add_argument("--name", required=True)
    parser.add_argument("--out", required=True)

    parser.add_argument(
        "--limit",
        type=int,
        default=0
    )

    args = parser.parse_args()

    sys.path.insert(0, args.repo)

    from src.data import (
        LeafDataset,
        load_split,
        load_class_names
    )

    from src.metrics import compute_metrics

    from src.benchmark import (
        TorchEngine,
        PteEngine
    )

    from sklearn.metrics import (
        confusion_matrix,
        classification_report
    )

    torch.manual_seed(42)
    torch.set_num_threads(2)

    out = Path(args.out)

    out.mkdir(parents=True, exist_ok=True)

    df = load_split("valid")

    if args.limit > 0:

        df = df.sample(
            n=min(args.limit, len(df)),
            random_state=0
        )

    df = df.reset_index(drop=True)

    dataset = LeafDataset(df)

    class_names = load_class_names()

    n_images = len(dataset)
    n_classes = len(class_names)

    assert n_classes == 38

    y_true = df["label"].to_numpy(dtype=np.int64)

    assert y_true.min() >= 0
    assert y_true.max() < n_classes

    manifest_hash = hashlib.sha256(
        df.to_csv(index=False).encode("utf-8")
    ).hexdigest()

    signature = {
        "split": "valid",
        "images": n_images,
        "classes": n_classes,
        "model_sha256": sha256_file(args.model),
        "manifest_sha256": manifest_hash,
        "evaluator_sha256": sha256_file(__file__),
        "torch": version("torch"),
        "executorch": version("executorch"),
        "pillow": version("pillow"),
        "scikit_learn": version("scikit-learn"),
        "torch_threads": torch.get_num_threads()
    }

    probs = np.zeros(
        (n_images, n_classes),
        dtype=np.float32
    )

    processed = 0
    elapsed_previous = 0.0

    partial_path = out / "partial.npz"

    if partial_path.exists():

        with np.load(
            partial_path,
            allow_pickle=False
        ) as previous:

            previous_signature = json.loads(
                previous["signature"].item()
            )

            assert previous_signature == signature, (
                "El respaldo parcial corresponde "
                "a otra configuracion"
            )

            processed = int(
                previous["processed"].item()
            )

            elapsed_previous = float(
                previous["elapsed"].item()
            )

            assert previous["probs"].shape == probs.shape

            assert 0 <= processed <= n_images

            probs[:] = previous["probs"]

        print("Respaldo parcial recuperado")
        print("Imagenes procesadas:", processed)

    print("=" * 65)
    print("EVALUACION:", args.name)
    print("=" * 65)

    print("Imagenes:", n_images)
    print("Clases:", n_classes)
    print("Modelo:", args.model)
    print("Destino:", out)

    if args.kind == "torch":

        engine = TorchEngine(args.checkpoint)

    else:

        engine = PteEngine(args.model)

    start = time.perf_counter()

    def save_partial(count):

        temporary = out / "partial.tmp.npz"

        elapsed = (
            elapsed_previous
            + time.perf_counter()
            - start
        )

        np.savez_compressed(
            temporary,
            probs=probs,
            processed=np.int64(count),
            elapsed=np.float64(elapsed),
            signature=json.dumps(
                signature,
                sort_keys=True
            )
        )

        os.replace(
            temporary,
            partial_path
        )

    with torch.inference_mode():

        for i in range(processed, n_images):

            x, label = dataset[i]

            assert int(label) == int(y_true[i])

            x = x.unsqueeze(0)

            logits = torch.as_tensor(
                engine(x)
            )

            assert logits.shape == (1, n_classes)

            assert torch.isfinite(logits).all().item()

            probability = torch.softmax(
                logits,
                dim=1
            )[0]

            probs[i] = (
                probability.detach().cpu().numpy()
            )

            count = i + 1

            if count % 500 == 0 or count == n_images:

                save_partial(count)

                elapsed = (
                    elapsed_previous
                    + time.perf_counter()
                    - start
                )

                print(
                    f"Progreso: {count}/{n_images}",
                    f"| {100 * count / n_images:.2f}%",
                    f"| Tiempo: {elapsed:.2f} s",
                    "| Guardado"
                )

    elapsed = (
        elapsed_previous
        + time.perf_counter()
        - start
    )

    assert np.isfinite(probs).all()

    assert np.allclose(
        probs.sum(axis=1),
        1.0,
        atol=1e-5
    )

    predictions = probs.argmax(axis=1)

    metrics = compute_metrics(
        y_true,
        probs,
        n_classes
    )

    metrics.update({
        "model": args.name,
        "split": "valid",
        "images": n_images,
        "correct": int(
            (predictions == y_true).sum()
        ),
        "incorrect": int(
            (predictions != y_true).sum()
        ),
        "evaluation_time_s": elapsed,
        "signature": signature
    })

    np.save(
        out / "probabilities.npy",
        probs
    )

    np.save(
        out / "labels.npy",
        y_true
    )

    df.to_csv(
        out / "manifest.csv",
        index=False
    )

    cm = confusion_matrix(
        y_true,
        predictions,
        labels=np.arange(n_classes)
    )

    pd.DataFrame(
        cm,
        index=class_names,
        columns=class_names
    ).to_csv(
        out / "confusion.csv"
    )

    report = classification_report(
        y_true,
        predictions,
        labels=np.arange(n_classes),
        target_names=class_names,
        output_dict=True,
        zero_division=0
    )

    pd.DataFrame(report).transpose().to_csv(
        out / "per_class.csv"
    )

    results = df.copy()

    results["predicted_label"] = predictions

    results["predicted_class"] = [
        class_names[i] for i in predictions
    ]

    results["confidence"] = probs.max(axis=1)

    results["correct"] = predictions == y_true

    results.to_csv(
        out / "predictions.csv",
        index=False
    )

    results[
        ~results["correct"]
    ].to_csv(
        out / "errors.csv",
        index=False
    )

    metrics_path = out / "metrics.json"

    metrics_path.write_text(
        json.dumps(
            metrics,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print("\nRESULTADOS")

    print(json.dumps(
        metrics,
        indent=2,
        ensure_ascii=False
    ))

    print("\nESTADO: EVALUACION COMPLETADA")


if __name__ == "__main__":
    main()
