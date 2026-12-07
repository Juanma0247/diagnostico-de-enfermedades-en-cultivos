import sys
import json
import time
import hashlib
import platform
import traceback
import importlib.metadata as metadata
from pathlib import Path

REPO = Path(sys.argv[1]).resolve()
REPORT = Path(sys.argv[2]).resolve()
RELEASE = REPO / "models" / "release"

sys.path.insert(0, str(REPO))

import torch
import psutil

from executorch.runtime import Runtime
from src.models import load_checkpoint

torch.manual_seed(42)
torch.set_num_threads(2)

EXPECTED = {
    "e1_mnv3_ce.pt":
        "486b93c0b2b7aa4f146e33c02f00dcf24879c62b808c4b3e6c76e35091147e56",
    "e1_mnv3_ce_fp32.pte":
        "f7a63cfb1a6093f3e4b5333d8feacee56772f77802fbf5ce61c2fcd9a9d0df90",
    "e1_mnv3_ce_int8.pte":
        "03af31a1ef902658e0e6c09636f0a4b18dc234dca63becff1dd87587934e5713",
    "android.pte":
        "03af31a1ef902658e0e6c09636f0a4b18dc234dca63becff1dd87587934e5713",
}

def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def rss_mib():
    return psutil.Process().memory_info().rss / (1024 ** 2)

results = {}
loaded = {}

report = {
    "task": "LEE-05",
    "stage": "W66.6.2-R2",
    "experiment": "e1_mnv3_ce",
    "quantization": "E6-Q03",
    "platform": platform.platform(),
    "python": platform.python_version(),
    "torch": torch.__version__,
    "executorch": metadata.version("executorch"),
    "device": "cpu",
    "torch_threads": torch.get_num_threads(),
    "models": results,
    "inferences": 0,
    "status": "PENDING",
}

try:
    # --------------------------------------
    # 1. Verificar hashes antes de cargar
    # --------------------------------------

    for name, expected in EXPECTED.items():
        path = RELEASE / name

        require(path.is_file(), f"Missing file: {name}")
        require(sha256(path) == expected, f"Hash mismatch: {name}")

    print("Model hashes: 4/4 verified", flush=True)

    # --------------------------------------
    # 2. Verificar etiquetas
    # --------------------------------------

    labels_path = RELEASE / "classes.json"

    labels = json.loads(
        labels_path.read_text(encoding="utf-8")
    )["classes"]

    labels = sorted(labels, key=lambda item: item["index"])

    require(len(labels) == 38, "Incorrect class count")

    require(
        [item["index"] for item in labels] == list(range(38)),
        "Incorrect class indices",
    )

    require(
        len({item["id"] for item in labels}) == 38,
        "Duplicated class identifiers",
    )

    require(
        sha256(labels_path) ==
        sha256(REPO / "labels" / "classes.json"),
        "Label files differ",
    )

    report["classes"] = len(labels)
    report["labels_sha256"] = sha256(labels_path)

    print("Labels: 38/38 verified", flush=True)

    # --------------------------------------
    # 3. Inspeccionar checkpoint PyTorch
    # --------------------------------------

    checkpoint_path = RELEASE / "e1_mnv3_ce.pt"

    checkpoint = torch.load(
        checkpoint_path,
        map_location="cpu",
        weights_only=True,
    )

    require(
        checkpoint["arch"] == "mobilenet_v3_large",
        "Unexpected architecture",
    )

    require(
        checkpoint["num_classes"] == 38,
        "Unexpected checkpoint class count",
    )

    require(
        checkpoint["class_names"] ==
        [item["id"] for item in labels],
        "Checkpoint class order differs",
    )

    report["checkpoint"] = {
        "architecture": checkpoint["arch"],
        "classes": checkpoint["num_classes"],
        "epoch": checkpoint["epoch"],
        "loss": checkpoint["loss"],
        "state_dict_entries": len(checkpoint["model"]),
    }

    del checkpoint

    # --------------------------------------
    # 4. Cargar modelo PyTorch oficial
    # --------------------------------------

    print("\nLoading PyTorch E1...", flush=True)

    rss_before = rss_mib()
    start = time.perf_counter()

    model, loaded_checkpoint = load_checkpoint(
        checkpoint_path,
        device="cpu",
    )

    require(
        isinstance(loaded_checkpoint, dict),
        "Unexpected checkpoint metadata type",
    )

    require(
        loaded_checkpoint["arch"] == "mobilenet_v3_large",
        "Loaded checkpoint architecture differs",
    )

    require(
        loaded_checkpoint["num_classes"] == 38,
        "Loaded checkpoint class count differs",
    )

    require(
        loaded_checkpoint["class_names"] ==
        [item["id"] for item in labels],
        "Loaded checkpoint class order differs",
    )

    require(
        loaded_checkpoint["epoch"] ==
        report["checkpoint"]["epoch"],
        "Loaded checkpoint epoch differs",
    )

    report["loader_return_type"] = "tuple"
    report["loader_return_length"] = 2
    report["loader_contract_verified"] = True

    del loaded_checkpoint

    elapsed = time.perf_counter() - start

    require(
        isinstance(model, torch.nn.Module),
        "Unexpected load_checkpoint return type",
    )

    require(not model.training, "Model not in evaluation mode")

    require(
        all(not module.training for module in model.modules()),
        "Some modules are in training mode",
    )

    parameter_count = sum(
        parameter.numel()
        for parameter in model.parameters()
    )

    require(
        parameter_count == 4250710,
        f"Unexpected parameter count: {parameter_count}",
    )

    require(
        all(
            parameter.device.type == "cpu"
            for parameter in model.parameters()
        ),
        "Non-CPU parameters detected",
    )

    require(
        all(
            bool(torch.isfinite(parameter).all())
            for parameter in model.parameters()
        ),
        "Non-finite model parameters",
    )

    loaded["pytorch"] = model

    results["pytorch"] = {
        "file": checkpoint_path.name,
        "sha256": sha256(checkpoint_path),
        "bytes": checkpoint_path.stat().st_size,
        "loaded": True,
        "evaluation_mode": not model.training,
        "parameters": parameter_count,
        "finite_parameters": True,
        "device": "cpu",
        "load_time_ms": elapsed * 1000,
        "rss_delta_mib": rss_mib() - rss_before,
        "inferences": 0,
    }

    print(
        f"PyTorch loaded: {parameter_count:,} parameters",
        flush=True,
    )

    # --------------------------------------
    # 5. Inicializar runtime ExecuTorch
    # --------------------------------------

    runtime = Runtime.get()

    require(runtime is not None, "Runtime unavailable")

    report["runtime_initialized"] = True

    # --------------------------------------
    # 6. Cargar los tres programas PTE
    # --------------------------------------

    pte_files = {
        "fp32": "e1_mnv3_ce_fp32.pte",
        "int8_q03": "e1_mnv3_ce_int8.pte",
        "android": "android.pte",
    }

    for key, filename in pte_files.items():
        path = RELEASE / filename

        print(f"\nLoading {filename}...", flush=True)

        rss_before = rss_mib()
        start = time.perf_counter()

        program = runtime.load_program(str(path))

        program_ms = (
            time.perf_counter() - start
        ) * 1000

        require(
            program is not None,
            f"Program unavailable: {filename}",
        )

        start = time.perf_counter()

        method = program.load_method("forward")

        method_ms = (
            time.perf_counter() - start
        ) * 1000

        require(
            method is not None,
            f"Forward unavailable: {filename}",
        )

        require(
            callable(getattr(method, "execute", None)),
            f"Execute unavailable: {filename}",
        )

        # Conservar programa y metodo durante la prueba.
        loaded[key] = (program, method)

        results[key] = {
            "file": filename,
            "sha256": sha256(path),
            "bytes": path.stat().st_size,
            "loaded": True,
            "program_loaded": True,
            "forward_loaded": True,
            "execute_available": True,
            "program_load_ms": program_ms,
            "method_load_ms": method_ms,
            "load_time_ms": program_ms + method_ms,
            "rss_delta_mib": rss_mib() - rss_before,
            "inferences": 0,
        }

        print(
            f"{filename}: program and forward loaded",
            flush=True,
        )

    # --------------------------------------
    # 7. Verificar integridad posterior
    # --------------------------------------

    for name, expected in EXPECTED.items():
        require(
            sha256(RELEASE / name) == expected,
            f"Model changed during loading: {name}",
        )

    report["models_loaded"] = len(loaded)

    report["pte_programs_loaded"] = sum(
        item.get("program_loaded", False)
        for item in results.values()
    )

    report["forward_methods_loaded"] = sum(
        item.get("forward_loaded", False)
        for item in results.values()
    )

    report["android_identical_to_q03"] = (
        results["android"]["sha256"] ==
        results["int8_q03"]["sha256"]
    )

    report["models_preserved"] = True

    require(
        report["models_loaded"] == 4,
        "Not all models were loaded",
    )

    require(
        report["forward_methods_loaded"] == 3,
        "Not all forward methods were loaded",
    )

    require(
        report["android_identical_to_q03"],
        "Android differs from Q03",
    )

    report["status"] = "MODELS_LOADED"

except Exception as exc:
    report["status"] = "FAILED"
    report["error"] = repr(exc)
    report["traceback"] = traceback.format_exc()

    traceback.print_exc()

finally:
    REPORT.write_text(
        json.dumps(
            report,
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        ) + "\n",
        encoding="utf-8",
    )

    print("\nMODEL LOADING REPORT")
    print(json.dumps(report, indent=2, ensure_ascii=False))

if report["status"] != "MODELS_LOADED":
    sys.exit(1)
