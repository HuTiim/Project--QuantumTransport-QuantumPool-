#!/usr/bin/env python3
"""Resume indicadores de caos quântico sem realizar plotagem.

Referências: separação espectral R26--R27, ergodicidade R18--R19,
resíduos R13--R15 e fator de Fano bidirecional R15a do DOCS/Report.md.
Os arquivos de entrada já foram produzidos pelos scripts numéricos do projeto.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"


def safe_mean(values: np.ndarray) -> float:
    """Calcula média de valores finitos sem ocultar NaNs."""
    finite = np.asarray(values)[np.isfinite(values)]
    return float(finite.mean()) if finite.size else float("nan")


def main() -> None:
    with np.load(DATA_DIR / "spectrum_deformed.npz") as spectrum:
        eigenvalues = np.asarray(spectrum["eigenvalues"], dtype=float)

    with np.load(DATA_DIR / "fano.npz") as fano:
        fano_valid = np.asarray(fano["fano"], dtype=float)
        fano_energies = np.asarray(fano["energies"], dtype=float)

    with np.load(DATA_DIR / "lead_observables.npz") as lead:
        iniquities = np.asarray(lead["iniquities"], dtype=float)

    with np.load(DATA_DIR / "convergence_validation.npz") as convergence:
        resolutions = np.asarray(convergence["resolutions"], dtype=int)
        residual_means = []
        residual_maxima = []
        differences = []
        for resolution in resolutions:
            residual = np.asarray(convergence[f"residual_{resolution}"], dtype=float)
            residual_means.append(safe_mean(residual))
            residual_maxima.append(float(np.max(np.abs(residual[np.isfinite(residual)]))))

    spacings = np.diff(eigenvalues)
    ratios = (
        np.minimum(spacings[:-1], spacings[1:])
        / np.maximum(spacings[:-1], spacings[1:])
    )

    np.savez(
        DATA_DIR / "quantum_chaos_indicators.npz",
        eigenvalues=eigenvalues,
        spacings=spacings,
        spacing_mean=np.asarray(spacings.mean()),
        spacing_cv=np.asarray(spacings.std() / spacings.mean()),
        level_ratios=ratios,
        level_ratio_mean=np.asarray(ratios.mean()),
        level_ratio_median=np.asarray(np.median(ratios)),
        goe_ratio=np.asarray(0.5307),
        gue_ratio=np.asarray(0.5996),
        poisson_ratio=np.asarray(0.3863),
        fano_energies=fano_energies,
        fano=fano_valid,
        fano_mean=np.asarray(safe_mean(fano_valid)),
        fano_valid_count=np.asarray(np.isfinite(fano_valid).sum()),
        iniquities=iniquities,
        iniquity_mean=np.asarray(safe_mean(iniquities)),
        resolutions=resolutions,
        residual_means=np.asarray(residual_means),
        residual_maxima=np.asarray(residual_maxima),
        geometry=np.asarray("deformed"),
    )
    print("Indicadores salvo em data/quantum_chaos_indicators.npz")


if __name__ == "__main__":
    main()
