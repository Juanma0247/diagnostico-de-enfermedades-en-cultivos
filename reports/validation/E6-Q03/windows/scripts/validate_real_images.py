import sys
import ast
import csv
import json
import time
import hashlib
import inspect
import platform
import traceback
import importlib.metadata as metadata
from pathlib import Path

REPO = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]).resolve()
PREVIOUS = Path(sys.argv[3]).resolve()

RELEASE = REPO / "models" / "release"
IMAGE_DIR = REPO / "notebooks" / "assets" / "examples"

sys.path.insert(0, str(REPO))

import numpy as np
import torch

from PIL import Image
from executorch.runtime import Runtime
from src.models import load_checkpoint
from src.data import eval_transform

SEED = 42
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
            value, indent=2,
            ensure_ascii=False,
            allow_nan=False,
        ) + "\n",
        encoding="utf-8",
    )

def save_csv(path, rows):
    require(bool(rows), "Empty CSV")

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

# Reutilizar exclusivamente la funcion compare
# del script sintetico previamente aprobado.
# No ejecutar su programa principal.

previous_tree = ast.parse(
    PREVIOUS.read_text(encoding="utf-8")
)

compare_nodes = [
    node for node in previous_tree.body
    if isinstance(node, ast.FunctionDef)
    and node.name == "compare"
]

require(
    len(compare_nodes) == 1,
    "Previous comparison function not unique",
)

comparison_module = ast.Module(
    body=compare_nodes,
    type_ignores=[],
)

exec(
    compile(
        comparison_module,
        str(PREVIOUS),
        "exec",
    ),
    globals(),
)

report = {
    "task": "LEE-05",
    "stage": "W66.6.4",
    "experiment": "e1_mnv3_ce",
    "quantization": "E6-Q03",
    "platform": platform.platform(),
    "python": platform.python_version(),
    "torch": torch.__version__,
    "executorch": metadata.version("executorch"),
    "device": "cpu",
    "torch_threads": torch.get_num_threads(),
    "seed": SEED,
    "rtol": RTOL,
    "atol": ATOL,
    "inferences": 0,
    "status": "PENDING",
}

try:
    # --------------------------------------
    # Integridad y etiquetas
    # --------------------------------------

    verify_models()

    labels_path = RELEASE / "classes.json"

    require(
        sha256(labels_path) ==
        "7dca5bde7c5dbc53d28935e090ba6b252986edbc84affa0ca96d70e2fb5634a1",
        "Label hash mismatch",
    )

    require(
        sha256(labels_path) ==
        sha256(REPO / "labels" / "classes.json"),
        "Labels differ",
    )

    labels = sorted(
        json.loads(
            labels_path.read_text(encoding="utf-8")
        )["classes"],
        key=lambda x: x["index"],
    )

    require(len(labels) == 38, "Invalid class count")

    require(
        [x["index"] for x in labels] == list(range(38)),
        "Invalid class indices",
    )

    class_ids = [item["id"] for item in labels]

    require(
        len(set(class_ids)) == 38,
        "Duplicate class identifiers",
    )

    class_to_index = {
        item["id"]: item["index"]
        for item in labels
    }

    # --------------------------------------
    # Preprocesamiento oficial
    # --------------------------------------

    transform = eval_transform()

    transform_source = Path(
        inspect.getsourcefile(eval_transform)
    ).resolve()

    require(
        transform_source == REPO / "src" / "data.py",
        "Unexpected transform source",
    )

    report["preprocessing"] = {
        "function": "src.data.eval_transform",
        "source_sha256": sha256(transform_source),
        "transform": str(transform),
        "color": "RGB",
        "input_shape": [1, 3, 224, 224],
        "input_dtype": "float32",
        "input_range": [0.0, 1.0],
        "normalization": "embedded_in_model",
    }

    report["comparison_source_sha256"] = sha256(PREVIOUS)

    print("\nOFFICIAL PREPROCESSING")
    print(transform)

    # --------------------------------------
    # Identificar imagenes y clases
    # --------------------------------------

    images = sorted(
        p for p in IMAGE_DIR.iterdir()
        if p.is_file()
        and p.suffix.lower() in {
            ".jpg", ".jpeg", ".png"
        }
    )

    require(len(images) == 8, "Expected eight images")

    image_rows = []
    tensors = []
    expected_indices = []

    for index, path in enumerate(images):

        # Los nombres siguen:
        # class_id__identifier.jpg
        # Se busca la clase canonica completa.

        matches = [
            class_id for class_id in class_ids
            if path.stem.startswith(class_id + "__")
        ]

        require(
            len(matches) == 1,
            f"Ambiguous image label: {path.name}",
        )

        class_id = matches[0]
        expected_index = class_to_index[class_id]

        with Image.open(path) as image:

            original_width, original_height = image.size
            original_mode = image.mode

            rgb = image.convert("RGB")

            x = transform(rgb).unsqueeze(0).contiguous()

        require(
            tuple(x.shape) == (1, 3, 224, 224),
            f"Invalid input shape: {path.name}",
        )

        require(
            x.dtype == torch.float32,
            "Invalid input dtype",
        )

        require(
            bool(torch.isfinite(x).all()),
            "Nonfinite input",
        )

        require(
            float(x.min()) >= 0.0
            and float(x.max()) <= 1.0,
            "Invalid input range",
        )

        tensors.append(x)
        expected_indices.append(expected_index)

        image_rows.append({
            "sample": index,
            "file": path.relative_to(REPO).as_posix(),
            "sha256": sha256(path),
            "original_width": original_width,
            "original_height": original_height,
            "original_mode": original_mode,
            "expected_index": expected_index,
            "expected_class": class_id,
            "input_min": float(x.min()),
            "input_max": float(x.max()),
            "tensor_sha256": hashlib.sha256(
                x.numpy().tobytes()
            ).hexdigest(),
        })

        print(
            f"Image {index+1}/8: {class_id}",
            flush=True,
        )

    report["images"] = len(image_rows)
    report["labels_identified"] = len(expected_indices)
    report["label_source"] = "example_filenames"
    report["classes"] = 38

    targets = np.asarray(
        expected_indices,
        dtype=np.int64,
    )

    # --------------------------------------
    # Cargar los cuatro modelos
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
        checkpoint["class_names"] == class_ids,
        "Checkpoint class order differs",
    )

    require(
        checkpoint["arch"] == "mobilenet_v3_large",
        "Invalid architecture",
    )

    require(
        not model.training,
        "Model not in evaluation mode",
    )

    require(
        sum(p.numel() for p in model.parameters()) == 4250710,
        "Unexpected parameter count",
    )

    del checkpoint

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
    # Inferencias
    # --------------------------------------

    n = len(tensors)

    outputs = {
        name: np.empty((n, 38), dtype=np.float32)
        for name in FILES
    }

    timings = {name: [] for name in FILES}

    prediction_rows = []

    start_total = time.perf_counter()

    with torch.inference_mode():

        for i, x in enumerate(tensors):

            for name in FILES:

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
                        "Unexpected output count",
                    )

                    y = result[0]

                elapsed = (
                    time.perf_counter() - start
                ) * 1000

                report["inferences"] += 1

                require(
                    isinstance(y, torch.Tensor),
                    "Invalid output type",
                )

                require(
                    tuple(y.shape) == (1, 38),
                    f"Invalid output shape: {name}",
                )

                require(
                    y.dtype == torch.float32,
                    "Invalid output dtype",
                )

                require(
                    bool(torch.isfinite(y).all()),
                    "Nonfinite output",
                )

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

                top1 = int(top3[0])

                row = {
                    "sample": i,
                    "file": image_rows[i]["file"],
                    "model": name,
                    "expected_index": int(targets[i]),
                    "expected_class": class_ids[targets[i]],
                    "predicted_index": top1,
                    "predicted_class": class_ids[top1],
                    "confidence": float(probabilities[top1]),
                    "top1_correct": bool(top1 == targets[i]),
                    "top3_correct": bool(targets[i] in top3),
                    "top3_indices": "|".join(
                        str(int(k)) for k in top3
                    ),
                    "top3_classes": "|".join(
                        class_ids[int(k)] for k in top3
                    ),
                    "top3_probabilities": "|".join(
                        f"{float(probabilities[k]):.8f}"
                        for k in top3
                    ),
                    "latency_ms": elapsed,
                }

                prediction_rows.append(row)

                print(
                    f"{i+1}/8 | {name} | "
                    f"{row['predicted_class']} | "
                    f"{row['confidence']:.4f} | "
                    f"correct={row['top1_correct']}",
                    flush=True,
                )

    report["duration_seconds"] = (
        time.perf_counter() - start_total
    )

    # --------------------------------------
    # Comparaciones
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
    # Resultados por modelo
    # --------------------------------------

    model_rows = []

    for name in FILES:

        rows = [
            row for row in prediction_rows
            if row["model"] == name
        ]

        values = outputs[name]

        correct = sum(
            row["top1_correct"] for row in rows
        )

        top3_correct = sum(
            row["top3_correct"] for row in rows
        )

        model_rows.append({
            "model": name,
            "images": len(rows),
            "correct": correct,
            "incorrect": len(rows) - correct,
            "accuracy_pct": correct / len(rows) * 100,
            "top3_correct": top3_correct,
            "top3_accuracy_pct":
                top3_correct / len(rows) * 100,
            "mean_confidence": float(np.mean([
                row["confidence"] for row in rows
            ])),
            "latency_mean_ms": float(
                np.mean(timings[name])
            ),
            "latency_std_ms": float(
                np.std(timings[name])
            ),
            "logits": int(values.size),
            "nan_count": int(np.isnan(values).sum()),
            "inf_count": int(np.isinf(values).sum()),
            "output_dtype": str(values.dtype),
        })

    report["models"] = model_rows

    report["total_logits"] = sum(
        row["logits"] for row in model_rows
    )

    # --------------------------------------
    # Comparacion individual por imagen
    # --------------------------------------

    comparison_rows = []

    for i, image in enumerate(image_rows):

        row = {
            "sample": i,
            "file": image["file"],
            "expected_class": image["expected_class"],
        }

        for name in FILES:

            index = int(np.argmax(outputs[name][i]))

            row[name] = class_ids[index]

            row[f"{name}_correct"] = bool(
                index == targets[i]
            )

        row["fp32_matches_pytorch"] = (
            row["fp32"] == row["pytorch"]
        )

        row["int8_matches_pytorch"] = (
            row["int8_q03"] == row["pytorch"]
        )

        row["android_matches_int8"] = (
            row["android"] == row["int8_q03"]
        )

        comparison_rows.append(row)

    # --------------------------------------
    # Criterios funcionales
    # --------------------------------------

    verify_models()

    images_preserved = all(
        sha256(REPO / row["file"]) == row["sha256"]
        for row in image_rows
    )

    fp32 = comparisons[0]
    android = comparisons[-1]

    criteria = {
        "images_8": len(image_rows) == 8,
        "labels_8": len(targets) == 8,
        "inferences_32": report["inferences"] == 32,
        "logits_1216": report["total_logits"] == 1216,
        "all_outputs_finite": all(
            row["nan_count"] == 0
            and row["inf_count"] == 0
            for row in model_rows
        ),
        "all_outputs_float32": all(
            row["output_dtype"] == "float32"
            for row in model_rows
        ),
        "fp32_top1_100": fp32["top1_matches"] == 8,
        "fp32_allclose_100": fp32["allclose_samples"] == 8,
        "android_exact_equal": android["exact_equal"],
        "model_hashes_preserved": True,
        "images_preserved": images_preserved,
    }

    report["criteria"] = criteria
    report["criteria_passed"] = sum(criteria.values())
    report["criteria_total"] = len(criteria)
    report["models_preserved"] = True
    report["images_preserved"] = images_preserved

    report["limitations"] = [
        "Eight repository examples only.",
        "Expected labels inferred from filenames.",
        "No independent verification of diagnostic labels.",
        "Sample accuracy is descriptive, not representative.",
        "No independent field-image validation.",
        "Timings without warmup in a shared process.",
        "Android PTE executed on Windows, not Android.",
        "No Android bitmap preprocessing parity test.",
    ]

    # --------------------------------------
    # Guardar evidencias
    # --------------------------------------

    save_csv(
        OUT / "image_manifest.csv",
        image_rows,
    )

    save_csv(
        OUT / "real_predictions.csv",
        prediction_rows,
    )

    save_csv(
        OUT / "real_comparisons.csv",
        comparisons,
    )

    save_csv(
        OUT / "real_models.csv",
        model_rows,
    )

    save_csv(
        OUT / "per_image_comparison.csv",
        comparison_rows,
    )

    np.savez_compressed(
        OUT / "real_logits.npz",
        expected_labels=targets,
        **outputs,
    )

    report["status"] = (
        "REAL_IMAGE_VALIDATION_PASSED"
        if all(criteria.values())
        else "REAL_IMAGE_VALIDATION_REVIEW_REQUIRED"
    )

except Exception as exc:

    report["status"] = "FAILED"
    report["error"] = repr(exc)
    report["traceback"] = traceback.format_exc()

    traceback.print_exc()

finally:

    save_json(
        OUT / "real_images_report.json",
        report,
    )

    print("\nREAL IMAGE VALIDATION REPORT")
    print(json.dumps(report, indent=2))

if report["status"] == "FAILED":
    sys.exit(1)
