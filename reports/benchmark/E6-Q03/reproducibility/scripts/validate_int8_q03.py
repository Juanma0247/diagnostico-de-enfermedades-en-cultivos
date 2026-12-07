
import sys
import json
import time
import hashlib

from pathlib import Path

import numpy as np
import torch

from src.benchmark import TorchEngine, PteEngine

repo = Path(sys.argv[1])
model_paths = json.loads(sys.argv[2])
report_path = Path(sys.argv[3])

torch.manual_seed(42)
torch.set_num_threads(2)

N_INPUTS = 100
N_CLASSES = 38

labels_json = json.loads(
    (repo / "labels/classes.json").read_text(
        encoding="utf-8"
    )
)

class_names = [
    c["id"]
    for c in sorted(
        labels_json["classes"],
        key=lambda c: c["index"]
    )
]

assert len(class_names) == N_CLASSES

print("=" * 65)
print("VALIDACION FUNCIONAL COMPARATIVA")
print("=" * 65)

print("Entradas:", N_INPUTS)
print("Semilla:", 42)
print("Hilos PyTorch:", torch.get_num_threads())

# ==========================================
# ENTRADAS IDENTICAS PARA TODOS LOS MODELOS
# ==========================================

generator = torch.Generator().manual_seed(42)

entradas = torch.rand(
    N_INPUTS,
    3,
    224,
    224,
    generator=generator,
    dtype=torch.float32
)

resultados = {}
auditoria = {}

# ==========================================
# EJECUCION DE LOS CUATRO MODELOS
# ==========================================

for nombre, ruta in model_paths.items():

    print("\nEvaluando:", nombre, flush=True)

    if nombre == "PyTorch":
        engine = TorchEngine(ruta)
    else:
        engine = PteEngine(ruta)

    logits = []

    inicio = time.perf_counter()

    with torch.no_grad():

        for i in range(N_INPUTS):

            x = entradas[i:i+1].contiguous()

            salida = torch.as_tensor(
                engine(x)
            ).detach().cpu()

            assert tuple(salida.shape) == (1, N_CLASSES)

            assert torch.isfinite(salida).all()

            logits.append(
                salida.numpy().copy()
            )

    duracion = time.perf_counter() - inicio

    logits = np.concatenate(
        logits,
        axis=0
    )

    assert logits.shape == (N_INPUTS, N_CLASSES)

    probs = torch.softmax(
        torch.from_numpy(logits),
        dim=1
    ).numpy()

    assert np.isfinite(probs).all()

    assert np.allclose(
        probs.sum(axis=1),
        1.0,
        atol=1e-5
    )

    resultados[nombre] = {
        "logits": logits,
        "probs": probs,
        "pred": probs.argmax(axis=1)
    }

    top3 = np.argsort(
        -probs[0]
    )[:3]

    auditoria[nombre] = {
        "inputs": N_INPUTS,
        "output_shape": list(logits.shape),
        "finite": True,
        "sha256": hashlib.sha256(
            Path(ruta).read_bytes()
        ).hexdigest(),
        "first_input_top3": [
            {
                "class_id": int(c),
                "class_name": class_names[c],
                "probability": float(probs[0, c])
            }
            for c in top3
        ],
        "execution_time_s": duracion
    }

    print("Dimensiones:", logits.shape)
    print("Valores finitos: OK")
    print("Probabilidades normalizadas: OK")

    print("Top-3 primera entrada:")

    for c in top3:

        print(
            class_names[c],
            f"{probs[0, c] * 100:.6f}%"
        )

    del engine


# ==========================================
# COMPARACION RESPECTO A PYTORCH
# ==========================================

ref = resultados["PyTorch"]

ref_top3 = np.argsort(
    -ref["probs"],
    axis=1
)[:, :3]

comparaciones = []

for nombre, actual in resultados.items():

    diff_logits = (
        actual["logits"] - ref["logits"]
    ).astype(np.float64)

    diff_probs = (
        actual["probs"] - ref["probs"]
    ).astype(np.float64)

    top3 = np.argsort(
        -actual["probs"],
        axis=1
    )[:, :3]

    fila = {
        "model": nombre,

        "top1_agreement_pct": float(
            np.mean(
                actual["pred"] == ref["pred"]
            ) * 100
        ),

        "top3_order_agreement_pct": float(
            np.mean(
                np.all(top3 == ref_top3, axis=1)
            ) * 100
        ),

        "top3_set_agreement_pct": float(
            np.mean(
                np.all(
                    np.sort(top3, axis=1)
                    == np.sort(ref_top3, axis=1),
                    axis=1
                )
            ) * 100
        ),

        "logits_mae": float(
            np.abs(diff_logits).mean()
        ),

        "logits_rmse": float(
            np.sqrt(
                np.mean(diff_logits**2)
            )
        ),

        "logits_max_error": float(
            np.abs(diff_logits).max()
        ),

        "probabilities_mae": float(
            np.abs(diff_probs).mean()
        ),

        "probabilities_max_error": float(
            np.abs(diff_probs).max()
        )
    }

    comparaciones.append(fila)

# ==========================================
# COMPARACION DIRECTA Q02 VS Q03
# ==========================================

q02 = resultados["INT8_Q02"]
q03 = resultados["INT8_Q03"]

comparacion_directa = {
    "top1_agreement_pct": float(
        np.mean(
            q02["pred"] == q03["pred"]
        ) * 100
    ),

    "different_predictions": int(
        (q02["pred"] != q03["pred"]).sum()
    ),

    "logits_mae": float(
        np.abs(
            q02["logits"] - q03["logits"]
        ).mean()
    ),

    "probabilities_mae": float(
        np.abs(
            q02["probs"] - q03["probs"]
        ).mean()
    )
}

# ==========================================
# GUARDAR RESULTADOS
# ==========================================

reporte = {
    "experiment": "E6-Q03",
    "validation_type": "synthetic_functional",
    "seed": 42,
    "inputs": N_INPUTS,
    "classes": N_CLASSES,
    "torch_version": torch.__version__,
    "torch_threads": torch.get_num_threads(),
    "audit": auditoria,
    "comparisons_vs_pytorch": comparaciones,
    "q02_vs_q03": comparacion_directa
}

report_path.write_text(
    json.dumps(reporte, indent=2),
    encoding="utf-8"
)

print("\nESTADO: VALIDACION FUNCIONAL COMPLETADA")
