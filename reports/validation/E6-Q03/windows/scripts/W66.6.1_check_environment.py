import sys
import os
import json
import platform
import importlib
import importlib.metadata as metadata
from pathlib import Path

packages = {
    "torch": ("torch", "2.14.1"),
    "torchvision": ("torchvision", "0.29.2"),
    "executorch": ("executorch", "1.5.1"),
    "torchao": ("torchao", "0.18.0"),
    "numpy": ("numpy", "2.2.6"),
    "pillow": ("PIL", "12.3.0"),
    "scikit-learn": ("sklearn", "1.7.2"),
    "psutil": ("psutil", "7.2.2"),
    "pandas": ("pandas", None),
    "huggingface_hub": ("huggingface_hub", None),
}

results = {}

for package, (module, expected) in packages.items():
    entry = {
        "expected": expected,
        "import_ok": False,
        "version": None,
        "version_match": None,
        "error": None,
    }

    try:
        importlib.import_module(module)
        entry["import_ok"] = True
        entry["version"] = metadata.version(package)

        if expected is not None:
            base = entry["version"].split("+")[0]
            entry["version_match"] = base == expected

    except Exception as exc:
        entry["error"] = repr(exc)

    results[package] = entry

import torch
import psutil

torch.set_num_threads(2)

from executorch.runtime import Runtime

runtime = Runtime.get()

# Verificar operaciones basicas, sin cargar modelos.
x = torch.zeros((1, 3, 224, 224), dtype=torch.float32)

tensor_ok = (
    tuple(x.shape) == (1, 3, 224, 224)
    and x.dtype == torch.float32
    and x.device.type == "cpu"
    and bool(torch.isfinite(x).all())
)

memory = psutil.virtual_memory()

report = {
    "python": platform.python_version(),
    "python_expected": "3.10.11",
    "python_match": platform.python_version() == "3.10.11",
    "executable": sys.executable,
    "prefix": sys.prefix,
    "virtual_environment": sys.prefix != sys.base_prefix,
    "platform": platform.platform(),
    "architecture": platform.machine(),
    "processor": os.environ.get(
        "PROCESSOR_IDENTIFIER", platform.processor()
    ),
    "cpu_logical": psutil.cpu_count(logical=True),
    "cpu_physical": psutil.cpu_count(logical=False),
    "ram_total_gib": memory.total / (1024 ** 3),
    "ram_available_gib": memory.available / (1024 ** 3),
    "torch_threads": torch.get_num_threads(),
    "torch_version": torch.__version__,
    "cuda_available": torch.cuda.is_available(),
    "execution_device": "cpu",
    "executorch_runtime_initialized": runtime is not None,
    "tensor_test_ok": tensor_ok,
    "packages": results,
    "imports_ok": sum(
        item["import_ok"] for item in results.values()
    ),
    "imports_total": len(results),
    "version_differences": [
        name for name, item in results.items()
        if item["version_match"] is False
    ],
    "models_loaded": 0,
    "inferences": 0,
}

Path(sys.argv[1]).write_text(
    json.dumps(report, indent=2, ensure_ascii=False) + "\n",
    encoding="utf-8",
)

print(json.dumps(report, indent=2, ensure_ascii=False))

if report["imports_ok"] != report["imports_total"]:
    sys.exit(2)

if not report["executorch_runtime_initialized"]:
    sys.exit(3)

if not report["tensor_test_ok"]:
    sys.exit(4)

if not report["virtual_environment"]:
    sys.exit(5)
