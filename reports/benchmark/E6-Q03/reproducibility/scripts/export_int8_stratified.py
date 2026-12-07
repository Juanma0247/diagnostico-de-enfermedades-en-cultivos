
import argparse
import hashlib
import inspect
import json
import os
import sys

from pathlib import Path


def sha256_file(path):

    h = hashlib.sha256()

    with open(path, "rb") as f:

        for chunk in iter(
            lambda: f.read(8 * 1024 * 1024),
            b""
        ):
            h.update(chunk)

    return h.hexdigest()


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument("--repo", required=True)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--data-dir", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--calibration", type=int, required=True)
    parser.add_argument("--threads", type=int, default=2)
    parser.add_argument("--dry-run", action="store_true")

    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    checkpoint = Path(args.checkpoint).resolve()
    manifest = Path(args.manifest).resolve()
    data_dir = Path(args.data_dir).resolve()
    out_dir = Path(args.out_dir).resolve()

    assert repo.is_dir()
    assert checkpoint.is_file()
    assert manifest.is_file()
    assert data_dir.is_dir()

    assert (
        sha256_file(manifest)
        == args.manifest_sha256
    ), "Hash del manifiesto incorrecto"

    os.environ["PDX_DATA_DIR"] = str(data_dir)
    os.environ["OMP_NUM_THREADS"] = str(args.threads)
    os.environ["MKL_NUM_THREADS"] = str(args.threads)

    sys.path.insert(0, str(repo))

    import pandas as pd
    import torch

    from torch.utils.data import DataLoader
    from src.data import LeafDataset, load_split
    from src.config import COLOR_DIR
    from src import export_executorch as exporter

    torch.manual_seed(42)
    torch.set_num_threads(args.threads)

    df = pd.read_csv(manifest)

    train = load_split("train")
    valid = load_split("valid")
    test = load_split("test")

    assert len(df) == args.calibration
    assert df["label"].nunique() == 38
    assert not df["path"].duplicated().any()

    paths = set(df["path"])

    assert paths.issubset(set(train["path"]))
    assert not paths.intersection(set(valid["path"]))
    assert not paths.intersection(set(test["path"]))

    groups = set(df["group"])

    assert not groups.intersection(set(valid["group"]))
    assert not groups.intersection(set(test["group"]))

    # Verificar etiquetas y metadatos contra TRAIN

    columnas = [
        "path",
        "label",
        "class_name",
        "group"
    ]

    esperado = (
        train.set_index("path")
        .loc[df["path"]]
        .reset_index()[columnas]
    )

    pd.testing.assert_frame_equal(
        df[columnas].reset_index(drop=True),
        esperado.reset_index(drop=True)
    )

    missing = [
        p for p in df["path"]
        if not (COLOR_DIR / p).is_file()
    ]

    assert not missing

    dataset = LeafDataset(
        df,
        root=COLOR_DIR
    )

    original_calibration = exporter.calibration_batches

    print("=" * 65)
    print("EXPORTADOR INT8 ESTRATIFICADO")
    print("=" * 65)

    print("Checkpoint:", checkpoint)
    print("Manifiesto:", manifest)
    print("Imagenes:", len(df))
    print("Clases:", df["label"].nunique())
    print("Destino:", out_dir)
    print("Firma original:",
          inspect.signature(original_calibration))
    print("Firma exportador:",
          inspect.signature(exporter.main))

    auditoria = {
        "calls": 0,
        "images": 0,
        "batches": 0
    }

    def stratified_calibration_batches(
        n_images,
        batch_size=32
    ):

        assert n_images == len(df)

        auditoria["calls"] += 1

        loader = DataLoader(
            dataset,
            batch_size=batch_size,
            shuffle=False,
            num_workers=0,
            drop_last=False
        )

        for x, y in loader:

            assert x.ndim == 4
            assert tuple(x.shape[1:]) == (3, 224, 224)
            assert x.dtype == torch.float32
            assert torch.isfinite(x).all()
            assert x.min().item() >= 0
            assert x.max().item() <= 1

            auditoria["images"] += len(x)
            auditoria["batches"] += 1

            print(
                "Calibracion:",
                auditoria["images"],
                "/",
                len(df),
                flush=True
            )

            yield x

    # Validar compatibilidad de las firmas

    inspect.signature(
        original_calibration
    ).bind(
        args.calibration,
        batch_size=32
    )

    inspect.signature(
        exporter.main
    ).bind(
        checkpoint,
        out_dir=out_dir,
        int8=True,
        n_calibration=args.calibration
    )

    # Sustitucion temporal en memoria.
    # No modifica el archivo original.

    exporter.calibration_batches = (
        stratified_calibration_batches
    )

    try:

        if args.dry_run:

            print("\nMODO: VERIFICACION SIN EXPORTAR")

            for batch in exporter.calibration_batches(
                args.calibration
            ):
                pass

        else:

            out_dir.mkdir(
                parents=True,
                exist_ok=True
            )

            exporter.main(
                checkpoint,
                out_dir=out_dir,
                int8=True,
                n_calibration=args.calibration
            )

        assert auditoria["calls"] == 1
        assert auditoria["images"] == args.calibration

    finally:

        exporter.calibration_batches = (
            original_calibration
        )

    resultado = {
        "mode": "dry_run" if args.dry_run else "export",
        "checkpoint": str(checkpoint),
        "checkpoint_sha256": sha256_file(checkpoint),
        "manifest": str(manifest),
        "manifest_sha256": sha256_file(manifest),
        "calibration_images": auditoria["images"],
        "calibration_batches": auditoria["batches"],
        "calibration_calls": auditoria["calls"],
        "classes": int(df["label"].nunique()),
        "torch_version": torch.__version__,
        "torch_threads": torch.get_num_threads(),
        "official_exporter_sha256": sha256_file(
            Path(exporter.__file__)
        )
    }

    print("\n" + "=" * 65)
    print("AUDITORIA DE CALIBRACION")
    print("=" * 65)

    print(json.dumps(resultado, indent=2))

    if not args.dry_run:

        audit_path = out_dir / "calibration_audit.json"

        audit_path.write_text(
            json.dumps(resultado, indent=2),
            encoding="utf-8"
        )

    print("\nESTADO: PROCEDIMIENTO COMPLETADO")


if __name__ == "__main__":
    main()
