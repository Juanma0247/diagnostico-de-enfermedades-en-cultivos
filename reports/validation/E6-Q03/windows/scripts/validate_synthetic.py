import sys
import csv
import json
import time
import hashlib
import platform
import traceback
import importlib.metadata as metadata
from pathlib import Path

REPO = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]).resolve()
RELEASE = REPO / "models" / "release"

sys.path.insert(0, str(REPO))

import numpy as np
import torch

from executorch.runtime import Runtime
from src.models import load_checkpoint

SEED = 42
N = 100
RTOL = 1e-4
ATOL = 1e-4

torch.manual_seed(SEED)
torch.set_num_threads(2)

FILES = {
    "pytorch": "e1_mnv3_ce.pt",
    "fp32": "e1_mnv3_ce_fp32.pte",
    "int8_q03": "e1_mnv3_ce_int8.pte",
    "android": "android.pte",
}

EXPECTED = {
    "pytorch":
        "486b93c0b2b7aa4f146e33c02f00dcf24879c62b808c4b3e6c76e35091147e56",
    "fp32":
        "f7a63cfb1a6093f3e4b5333d8feacee56772f77802fbf5ce61c2fcd9a9d0df90",
    "int8_q03":
        "03af31a1ef902658e0e6c09636f0a4b18dc234dca63becff1dd87587934e5713",
    "android":
        "03af31a1ef902658e0e6c09636f0a4b18dc234dca63becff1dd87587934e5713",
}

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def save_json(path, value):
    path.write_text(
        json.dumps(
            value,
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        ) + "\n",
        encoding="utf-8",
    )

def save_csv(path, rows):
    require(len(rows) > 0, "Empty CSV")

    with path.open(
        "w", encoding="utf-8", newline=""
    ) as f:
        writer = csv.DictWriter(
            f, fieldnames=list(rows[0])
        )
        writer.writeheader()
        writer.writerows(rows)

def verify_models():
    for name, filename in FILES.items():
        require(
            sha256(RELEASE / filename) == EXPECTED[name],
            f"Model hash mismatch: {name}",
        )

def compare(a, b, name_a, name_b):
    a64 = a.astype(np.float64)
    b64 = b.astype(np.float64)

    delta = a64 - b64

    top_a = np.argsort(
        -a64, axis=1, kind="stable"
    )[:, :3]

    top_b = np.argsort(
        -b64, axis=1, kind="stable"
    )[:, :3]

    top1 = top_a[:, 0] == top_b[:, 0]

    ordered = np.all(top_a == top_b, axis=1)

    unordered = np.all(
        np.sort(top_a, axis=1) ==
        np.sort(top_b, axis=1),
        axis=1,
    )

    close = np.all(
        np.isclose(
            a64, b64, rtol=RTOL, atol=ATOL
        ),
        axis=1,
    )

    exact = np.all(a == b, axis=1)

    pa = torch.softmax(
        torch.from_numpy(a64), dim=1
    ).numpy()

    pb = torch.softmax(
        torch.from_numpy(b64), dim=1
    ).numpy()

    return {
        "reference": name_a,
        "candidate": name_b,
        "samples": len(a),
        "top1_matches": int(top1.sum()),
        "top1_agreement_pct": float(top1.mean() * 100),
        "top3_ordered_pct": float(ordered.mean() * 100),
        "top3_set_pct": float(unordered.mean() * 100),
        "allclose_samples": int(close.sum()),
        "allclose_pct": float(close.mean() * 100),
        "exact_samples": int(exact.sum()),
        "exact_equal": bool(np.array_equal(a, b)),
        "logits_mae": float(np.abs(delta).mean()),
        "logits_rmse": float(np.sqrt((delta ** 2).mean())),
        "logits_max_abs": float(np.abs(delta).max()),
        "probability_mae": float(np.abs(pa - pb).mean()),
        "probability_max_abs": float(np.abs(pa - pb).max()),
    }

report = {
    "task": "LEE-05",
    "stage": "W66.6.3",
    "experiment": "e1_mnv3_ce",
    "quantization": "E6-Q03",
    "platform": platform.platform(),
    "python": platform.python_version(),
    "torch": torch.__version__,
    "executorch": metadata.version("executorch"),
    "device": "cpu",
    "torch_threads": torch.get_num_threads(),
    "seed": SEED,
    "samples": N,
    "rtol": RTOL,
    "atol": ATOL,
    "input_shape": [1, 3, 224, 224],
    "output_shape": [1, 38],
    "input_dtype": "float32",
    "input_range": [0.0, 1.0],
    "inferences": 0,
    "status": "PENDING",
}

try:
    verify_models()

    print("Model hashes: 4/4 verified", flush=True)

    labels_path = RELEASE / "classes.json"

    labels = json.loads(
        labels_path.read_text(encoding="utf-8")
    )["classes"]

    labels = sorted(labels, key=lambda x: x["index"])

    require(len(labels) == 38, "Invalid class count")

    require(
        [x["index"] for x in labels] == list(range(38)),
        "Invalid class indices",
    )

    require(
        sha256(labels_path) ==
        sha256(REPO / "labels" / "classes.json"),
        "Labels differ",
    )

    # --------------------------------------
    # Cargar PyTorch: contrato confirmado R1
    # --------------------------------------

    model, checkpoint = load_checkpoint(
        RELEASE / FILES["pytorch"],
        device="cpu",
    )

    require(
        isinstance(model, torch.nn.Module),
        "Invalid PyTorch model",
    )

    require(
        isinstance(checkpoint, dict),
        "Invalid checkpoint metadata",
    )

    require(
        checkpoint["class_names"] ==
        [item["id"] for item in labels],
        "Checkpoint class order differs",
    )

    require(
        checkpoint["arch"] == "mobilenet_v3_large",
        "Invalid architecture",
    )

    require(not model.training, "Model not in eval mode")

    require(
        sum(p.numel() for p in model.parameters()) == 4250710,
        "Invalid parameter count",
    )

    del checkpoint

    # --------------------------------------
    # Cargar programas PTE
    # --------------------------------------

    runtime = Runtime.get()

    programs = {}
    methods = {}

    for name in ("fp32", "int8_q03", "android"):
        programs[name] = runtime.load_program(
            str(RELEASE / FILES[name])
        )

        methods[name] = programs[name].load_method(
            "forward"
        )

    report["models_loaded"] = 4

    print("Models loaded: 4/4", flush=True)

    # --------------------------------------
    # Generar entradas reproducibles
    # --------------------------------------

    generator = torch.Generator(device="cpu")
    generator.manual_seed(SEED)

    inputs = torch.rand(
        (N, 3, 224, 224),
        generator=generator,
        dtype=torch.float32,
        device="cpu",
    )

    require(
        bool(torch.isfinite(inputs).all()),
        "Invalid synthetic inputs",
    )

    require(
        float(inputs.min()) >= 0.0 and
        float(inputs.max()) <= 1.0,
        "Input range mismatch",
    )

    report["input_min"] = float(inputs.min())
    report["input_max"] = float(inputs.max())

    report["input_tensor_sha256"] = hashlib.sha256(
        inputs.numpy().tobytes()
    ).hexdigest()

    outputs = {
        name: np.empty((N, 38), dtype=np.float32)
        for name in FILES
    }

    timings = {name: [] for name in FILES}
    predictions = []

    start_total = time.perf_counter()

    # --------------------------------------
    # Ejecutar 400 inferencias
    # --------------------------------------

    with torch.inference_mode():

        for i in range(N):

            x = inputs[i:i+1].contiguous()

            row = {"sample": i}

            for name in FILES:

                # Copia independiente para cada motor.
                x_model = x.clone()

                start = time.perf_counter()

                if name == "pytorch":
                    y = model(x_model)
                else:
                    result = methods[name].execute(
                        [x_model]
                    )

                    require(
                        len(result) == 1,
                        f"Unexpected output count: {name}",
                    )

                    y = result[0]

                elapsed = (
                    time.perf_counter() - start
                ) * 1000

                report["inferences"] += 1

                require(
                    isinstance(y, torch.Tensor),
                    f"Invalid output type: {name}",
                )

                require(
                    tuple(y.shape) == (1, 38),
                    f"Invalid output shape: {name}",
                )

                require(
                    y.dtype == torch.float32,
                    f"Invalid output dtype: {name}",
                )

                require(
                    bool(torch.isfinite(y).all()),
                    f"NaN or Inf: {name}, sample {i}",
                )

                # Copiar la salida: algunos runtimes
                # reutilizan sus buffers de memoria.
                values = (
                    y.detach().cpu().numpy().copy()[0]
                )

                outputs[name][i] = values
                timings[name].append(elapsed)

                probabilities = torch.softmax(
                    torch.from_numpy(values), dim=0
                ).numpy()

                top3 = np.argsort(
                    -values, kind="stable"
                )[:3]

                row[f"{name}_top1"] = int(top3[0])

                row[f"{name}_class"] = (
                    labels[int(top3[0])]["id"]
                )

                row[f"{name}_confidence"] = float(
                    probabilities[top3[0]]
                )

                row[f"{name}_top3"] = "|".join(
                    str(int(k)) for k in top3
                )

                row[f"{name}_latency_ms"] = elapsed

            predictions.append(row)

            if (i + 1) % 10 == 0:
                print(
                    f"Progress: {i+1}/{N} samples; "
                    f"{report['inferences']}/400 inferences",
                    flush=True,
                )

    report["duration_seconds"] = (
        time.perf_counter() - start_total
    )

    # --------------------------------------
    # Comparaciones numericas
    # --------------------------------------

    pairs = [
        ("pytorch", "fp32"),
        ("pytorch", "int8_q03"),
        ("pytorch", "android"),
        ("fp32", "int8_q03"),
        ("int8_q03", "android"),
    ]

    comparisons = [
        compare(outputs[a], outputs[b], a, b)
        for a, b in pairs
    ]

    report["comparisons"] = comparisons

    # --------------------------------------
    # Resumen por modelo
    # --------------------------------------

    model_rows = []

    for name in FILES:

        values = outputs[name]

        row = {
            "model": name,
            "file": FILES[name],
            "sha256": EXPECTED[name],
            "inferences": len(timings[name]),
            "logits": int(values.size),
            "nan_count": int(np.isnan(values).sum()),
            "inf_count": int(np.isinf(values).sum()),
            "output_dtype": str(values.dtype),
            "logit_min": float(values.min()),
            "logit_max": float(values.max()),
            "latency_mean_ms": float(
                np.mean(timings[name])
            ),
            "latency_std_ms": float(
                np.std(timings[name])
            ),
        }

        model_rows.append(row)

    report["models"] = model_rows

    report["total_logits"] = sum(
        row["logits"] for row in model_rows
    )

    # --------------------------------------
    # Criterios funcionales
    # --------------------------------------

    fp32 = comparisons[0]
    android = comparisons[-1]

    verify_models()

    criteria = {
        "inferences_400": report["inferences"] == 400,
        "logits_15200": report["total_logits"] == 15200,
        "all_outputs_finite": all(
            row["nan_count"] == 0 and
            row["inf_count"] == 0
            for row in model_rows
        ),
        "all_outputs_float32": all(
            row["output_dtype"] == "float32"
            for row in model_rows
        ),
        "fp32_top1_100": fp32["top1_matches"] == N,
        "fp32_allclose_100": fp32["allclose_samples"] == N,
        "android_exact_equal": android["exact_equal"],
        "model_hashes_preserved": True,
    }

    report["criteria"] = criteria

    report["criteria_passed"] = sum(
        bool(value) for value in criteria.values()
    )

    report["criteria_total"] = len(criteria)

    report["models_preserved"] = True

    report["limitations"] = [
        "Synthetic inputs do not measure diagnostic accuracy.",
        "Timings include first executions without warmup.",
        "Models share a single process.",
        "Effective XNNPACK thread count is not verified.",
        "Android PTE was executed on Windows, not Android.",
    ]

    # --------------------------------------
    # Guardar evidencias
    # --------------------------------------

    save_csv(
        OUT / "synthetic_predictions.csv",
        predictions,
    )

    save_csv(
        OUT / "synthetic_comparisons.csv",
        comparisons,
    )

    save_csv(
        OUT / "synthetic_models.csv",
        model_rows,
    )

    np.savez_compressed(
        OUT / "synthetic_logits.npz",
        **outputs,
    )

    report["status"] = (
        "SYNTHETIC_VALIDATION_PASSED"
        if all(criteria.values())
        else "SYNTHETIC_VALIDATION_REVIEW_REQUIRED"
    )

except Exception as exc:

    report["status"] = "FAILED"
    report["error"] = repr(exc)
    report["traceback"] = traceback.format_exc()

    traceback.print_exc()

finally:

    save_json(
        OUT / "synthetic_report.json",
        report,
    )

    print("\nSYNTHETIC VALIDATION REPORT")
    print(json.dumps(report, indent=2))

if report["status"] == "FAILED":
    sys.exit(1)
