#!/usr/bin/env python3
"""Resume indicadores de caos quântico sem realizar plotagem.

Referências: separação espectral R26--R27, ergodicidade R18--R19,
resíduos R13--R15 e fator de Fano bidirecional R15a do DOCS/Report.md.
Os arquivos de entrada já foram produzidos pelos scripts numéricos do projeto.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from scipy import stats


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"


def safe_mean(values: np.ndarray) -> float:
    """Calcula média de valores finitos sem ocultar NaNs."""
    finite = np.asarray(values)[np.isfinite(values)]
    return float(finite.mean()) if finite.size else float("nan")


def unfold_spectrum(eigenvalues: np.ndarray, edge_fraction: float = 0.05) -> tuple[np.ndarray, np.ndarray]:
    """Desenrola ρ(E) ajustando N(E) e retorna níveis e espaçamentos normalizados (R26--R27)."""
    energies = np.sort(np.asarray(eigenvalues, dtype=float))
    energies = energies[np.isfinite(energies)]
    if energies.size < 20:
        return np.array([]), np.array([])

    lo = int(np.ceil(edge_fraction * energies.size))
    hi = int(np.floor((1.0 - edge_fraction) * energies.size))
    sample = energies[lo:hi]
    if sample.size < 12:
        return np.array([]), np.array([])

    cumulative = np.arange(lo, hi, dtype=float) + 1.0
    degree = min(5, max(2, sample.size // 20))
    coefficients = np.polyfit(sample, cumulative, degree)
    integrated_density = np.polyval(coefficients, sample)
    spacings = np.diff(integrated_density)
    spacings = spacings[np.isfinite(spacings) & (spacings > 0)]
    if spacings.size:
        spacings = spacings / spacings.mean()
    return sample, spacings


def spacing_ratios(spacings: np.ndarray) -> np.ndarray:
    """Calcula r_n = min(s_n,s_{n+1})/max(s_n,s_{n+1}) pela Eq. R27."""
    if spacings.size < 3:
        return np.array([])
    return np.minimum(spacings[:-1], spacings[1:]) / np.maximum(spacings[:-1], spacings[1:])


def sector_summary(sector_eigenvalues: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    """Desenrola cada setor separadamente e testa Poisson versus GOE (R26--R27)."""
    summary: dict[str, np.ndarray] = {}
    for name, eigenvalues in sector_eigenvalues.items():
        _, spacings = unfold_spectrum(eigenvalues)
        ratios = spacing_ratios(spacings)
        summary[f"{name}_unfolded_spacings"] = spacings
        summary[f"{name}_level_ratios"] = ratios
        summary[f"{name}_ratio_mean"] = np.asarray(ratios.mean()) if ratios.size else np.asarray(np.nan)
        ci_low, ci_high = bootstrap_ratio_mean(ratios)
        summary[f"{name}_ratio_ci95"] = np.asarray([ci_low, ci_high])

        if spacings.size:
            poisson_stat, poisson_p = stats.kstest(
                spacings, poisson_spacing_cdf, method="asymp"
            )
            goe_stat, goe_p = stats.kstest(
                spacings, goe_spacing_cdf, method="asymp"
            )
        else:
            poisson_stat = poisson_p = goe_stat = goe_p = np.nan
        summary[f"{name}_ks_poisson_statistic"] = np.asarray(poisson_stat)
        summary[f"{name}_ks_poisson_pvalue"] = np.asarray(poisson_p)
        summary[f"{name}_ks_goe_statistic"] = np.asarray(goe_stat)
        summary[f"{name}_ks_goe_pvalue"] = np.asarray(goe_p)
    return summary


def goe_spacing_cdf(spacings: np.ndarray) -> np.ndarray:
    """Avalia a CDF GOE aproximada usada no teste espectral R26--R27."""
    values = np.asarray(spacings, dtype=float)
    return 1.0 - np.exp(-(np.pi / 4.0) * values ** 2)


def poisson_spacing_cdf(spacings: np.ndarray) -> np.ndarray:
    """Avalia a CDF Poisson usada como hipótese nula regular R26--R27."""
    return 1.0 - np.exp(-np.asarray(spacings, dtype=float))


def bootstrap_ratio_mean(ratios: np.ndarray, samples: int = 2000, seed: int = 2026) -> tuple[float, float]:
    """Estima intervalo bootstrap de 95% para o r médio pela Eq. R27."""
    ratios = np.asarray(ratios)[np.isfinite(ratios)]
    if ratios.size < 2:
        return float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    bootstrap = rng.choice(ratios, size=(samples, ratios.size), replace=True).mean(axis=1)
    return tuple(np.quantile(bootstrap, [0.025, 0.975]).tolist())


def main() -> None:
    with np.load(DATA_DIR / "spectrum_deformed.npz") as spectrum:
        eigenvalues = np.asarray(spectrum["eigenvalues"], dtype=float)
        sector_eigenvalues = {}
        for name in np.asarray(spectrum["sector_names"], dtype=str):
            sector_eigenvalues[str(name)] = np.asarray(spectrum[str(name)], dtype=float)

    with np.load(DATA_DIR / "fano.npz") as fano:
        fano_valid = np.asarray(fano["fano"], dtype=float)
        fano_energies = np.asarray(fano["energies"], dtype=float)

    with np.load(DATA_DIR / "lead_observables.npz") as lead:
        iniquities = np.asarray(lead["iniquities"], dtype=float)

    with np.load(DATA_DIR / "convergence_validation.npz") as convergence:
        resolutions = np.asarray(convergence["resolutions"], dtype=int)
        residual_means = []
        residual_maxima = []
        for resolution in resolutions:
            residual = np.asarray(convergence[f"residual_{resolution}"], dtype=float)
            residual_means.append(safe_mean(residual))
            residual_maxima.append(float(np.max(np.abs(residual[np.isfinite(residual)]))))

    _, unfolded_spacings = unfold_spectrum(eigenvalues)
    unfolded_ratios = spacing_ratios(unfolded_spacings)
    raw_spacings = np.diff(eigenvalues)
    raw_ratios = spacing_ratios(raw_spacings)
    sector_data = sector_summary(sector_eigenvalues)

    global_poisson_stat, global_poisson_p = stats.kstest(
        unfolded_spacings, poisson_spacing_cdf, method="asymp"
    ) if unfolded_spacings.size else (np.nan, np.nan)
    global_goe_stat, global_goe_p = stats.kstest(
        unfolded_spacings, goe_spacing_cdf, method="asymp"
    ) if unfolded_spacings.size else (np.nan, np.nan)
    global_ci_low, global_ci_high = bootstrap_ratio_mean(unfolded_ratios)

    np.savez(
        DATA_DIR / "quantum_chaos_indicators.npz",
        eigenvalues=eigenvalues,
        eigenvalue_count=np.asarray(eigenvalues.size),
        spacings=raw_spacings,
        unfolded_spacings=unfolded_spacings,
        spacing_mean=np.asarray(raw_spacings.mean()),
        spacing_cv=np.asarray(raw_spacings.std() / raw_spacings.mean()),
        level_ratios=unfolded_ratios,
        level_ratio_mean=np.asarray(unfolded_ratios.mean()) if unfolded_ratios.size else np.asarray(np.nan),
        level_ratio_median=np.asarray(np.median(unfolded_ratios)) if unfolded_ratios.size else np.asarray(np.nan),
        raw_level_ratios=raw_ratios,
        sector_names=np.asarray(list(sector_eigenvalues), dtype=str),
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
        global_ratio_ci95=np.asarray([global_ci_low, global_ci_high]),
        global_ks_poisson_statistic=np.asarray(global_poisson_stat),
        global_ks_poisson_pvalue=np.asarray(global_poisson_p),
        global_ks_goe_statistic=np.asarray(global_goe_stat),
        global_ks_goe_pvalue=np.asarray(global_goe_p),
        **{name: values for name, values in sector_eigenvalues.items()},
        **sector_data,
    )
    print("Indicadores salvo em data/quantum_chaos_indicators.npz")


if __name__ == "__main__":
    main()
