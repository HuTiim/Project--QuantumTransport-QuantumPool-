#!/usr/bin/env python3
"""Testa sensibilidades geométricas e independência de inferência de caos.

Referências: matriz de Smith R28--R30, suscetibilidade R31--R33,
transportes R12--R15 e densidade R16--R19 do DOCS/Report.md.
Salva apenas dados numéricos em `.npz`; não realiza plotagem.
"""

from __future__ import annotations

import sys
from pathlib import Path

import kwant
import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
sys.path.insert(0, str(ROOT / "scripts"))

import build_geometries as geometry
import calculate_transport as transport


def parameterized_contour(scale: float, n: int = 721) -> np.ndarray:
    """Muda a amplitude das deformações mantendo o termo radial médio pela Eq. R31."""
    theta = np.linspace(-np.pi, np.pi, n, endpoint=False)
    harmonics = (
        0.55 * np.cos(6.0 * theta)
        + 0.22 * np.cos(18.0 * theta)
        + 0.12 * np.cos(24.0 * theta)
    )
    radius = 0.20 * (1.0 + scale * harmonics)
    return np.column_stack((0.5 + radius * np.cos(theta),
                            0.5 + radius * np.sin(theta)))


def build_sensitivity_system(size: int, scale: float) -> tuple[np.ndarray, kwant.builder.FiniteSystem]:
    """Constrói cavidade e dois leads para uma deformação parametrizada."""
    contour = parameterized_contour(scale)
    contour_lattice = geometry.contour_to_lattice(contour, (size, size))
    _, lattice, mask, _ = geometry.make_kwant_cavity(contour_lattice, (size, size))

    targets = np.asarray([[0.25, 0.50], [0.75, 0.50]], dtype=float)
    targets_lattice = np.rint(targets * (size - 1)).astype(int)
    terminals, normals = geometry.project_terminals_to_boundary(mask, targets_lattice)

    cavity, lattice = transport.make_cavity_from_mask(mask)
    system = transport.add_semi_infinite_leads(cavity, lattice, mask, terminals, normals, lead_width=7)
    return mask, system


def scattering_matrix(system: kwant.builder.FiniteSystem, energy: float) -> np.ndarray:
    """Obtém a matriz S completa pelas Eqs. R12--R14."""
    scattering = kwant.smatrix(system, energy)
    blocks = []
    for drain in range(len(system.leads)):
        blocks.append(np.hstack([
            scattering.submatrix(drain, source)
            for source in range(len(system.leads))
        ]))
    return np.vstack(blocks)


def smith_times(system: kwant.builder.FiniteSystem, energies: np.ndarray, delta: float) -> tuple[np.ndarray, np.ndarray]:
    """Calcula delay de Wigner e tempos próprios pela matriz de Smith R28--R30."""
    wigner = np.full(energies.size, np.nan)
    eigen_times = np.full((energies.size, sum(len(lead.modes(energies[0])[0].momenta) for lead in system.leads)), np.nan)
    for index, energy in enumerate(energies):
        if energy - delta <= -2.0 or energy + delta >= 2.0:
            continue
        try:
            s_minus = scattering_matrix(system, float(energy - delta))
            s_plus = scattering_matrix(system, float(energy + delta))
            s_matrix = scattering_matrix(system, float(energy))
        except Exception:
            continue
        if s_minus.shape != s_plus.shape or s_minus.shape != s_matrix.shape:
            continue
        derivative = (s_plus - s_minus) / (2.0 * delta)
        q_matrix = -1j * s_matrix.conj().T @ derivative
        q_hermitian = 0.5 * (q_matrix + q_matrix.conj().T)
        eigenvalues = np.linalg.eigvalsh(q_hermitian)
        if eigenvalues.size:
            eigen_times[index, :eigenvalues.size] = eigenvalues
            wigner[index] = float(np.trace(q_matrix).real / eigenvalues.size)
    return wigner, eigen_times


def calculate_scale(size: int, scale: float, energies: np.ndarray) -> dict[str, np.ndarray]:
    """Calcula transporte, densidade, iniquidade e delay para uma geometria."""
    mask, system = build_sensitivity_system(size, scale)
    transmissions = np.zeros((energies.size, 2, 2), dtype=float)
    densities = np.zeros((energies.size, 2, size * size), dtype=float)
    iniquities = np.zeros((energies.size, 2), dtype=float)

    for energy_index, energy in enumerate(energies):
        try:
            scattering = kwant.smatrix(system, float(energy))
            for source in range(2):
                for drain in range(2):
                    transmissions[energy_index, drain, source] = scattering.transmission(drain, source)

            wave_function = kwant.wave_function(system, float(energy))
            for source in range(2):
                wavefunctions = wave_function(source)
                with np.errstate(over="ignore", invalid="ignore"):
                    density = np.real(np.sum(np.abs(wavefunctions) ** 2, axis=0))
                if not np.all(np.isfinite(density)):
                    continue
                full_density = np.zeros(size * size, dtype=float)
                for site_index, site in enumerate(system.sites):
                    lattice_x = int(site.pos[0] + size // 2)
                    lattice_y = int(site.pos[1] + size // 2)
                    full_density[lattice_y * size + lattice_x] = density[site_index]
                total = float(full_density.sum())
                densities[energy_index, source] = full_density
                if total > 0 and np.isfinite(total):
                    iniquities[energy_index, source] = float(
                        np.sum(full_density ** 2) / (total ** 2)
                    )
        except Exception:
            transmissions[energy_index, :, :] = np.nan
            densities[energy_index, :, :] = np.nan
            iniquities[energy_index, :] = np.nan

    central_delta = 0.02
    wigner, eigen_times = smith_times(system, energies, central_delta)
    return {
        "scale": np.asarray(scale),
        "mask": mask,
        "energies": energies,
        "transmissions": transmissions,
        "densities": densities,
        "iniquities": iniquities,
        "wigner": wigner,
        "eigen_times": eigen_times,
        "smith_delta": np.asarray(central_delta),
    }


def main() -> None:
    """Executa varredura de amplitude e salva todas as métricas R28--R33."""
    scales = np.asarray([0.0, 0.25, 0.50, 0.75, 1.00], dtype=float)
    energies = np.linspace(-1.8, 1.8, 37)
    energies[np.abs(energies) < 1e-10] = np.nextafter(0.0, 1.0)

    results = {scale: calculate_scale(120, float(scale), energies) for scale in scales}

    output = {
        "scales": scales,
        "energies": energies,
        "lattice_size": np.asarray(120),
    }
    transmission_sensitivity = np.zeros((scales.size - 1, energies.size), dtype=float)
    density_distance = np.zeros((scales.size - 1, energies.size), dtype=float)
    iniquity_change = np.zeros((scales.size - 1, energies.size), dtype=float)

    reference = results[scales[0]]
    for index, scale in enumerate(scales[1:], start=1):
        current = results[scale]
        difference = np.abs(current["transmissions"][:, 1, 0] - reference["transmissions"][:, 1, 0])
        denominator = np.abs(reference["transmissions"][:, 1, 0]) + 1e-12
        transmission_sensitivity[index - 1] = difference / denominator

        common = np.maximum(reference["densities"][:, 0], 0.0) + np.maximum(current["densities"][:, 0], 0.0)
        density_difference = np.abs(reference["densities"][:, 0] - current["densities"][:, 0])
        density_distance[index - 1] = np.sum(density_difference, axis=1) / (np.sum(common, axis=1) + 1e-12)
        iniquity_change[index - 1] = np.abs(current["iniquities"][:, 0] - reference["iniquities"][:, 0])

    for scale in scales:
        current = results[scale]
        output[f"mask_{scale:.2f}"] = current["mask"]
        output[f"transmissions_{scale:.2f}"] = current["transmissions"]
        output[f"densities_{scale:.2f}"] = current["densities"]
        output[f"iniquities_{scale:.2f}"] = current["iniquities"]
        output[f"wigner_{scale:.2f}"] = current["wigner"]
        output[f"eigen_times_{scale:.2f}"] = current["eigen_times"]

    output["transmission_relative_sensitivity"] = transmission_sensitivity
    output["density_relative_variation"] = density_distance
    output["iniquity_absolute_change"] = iniquity_change

    wigner_quantiles = {}
    wigner_kruskal_samples = []
    wigner_ks_against_reference = {}
    for scale in scales:
        wigner = np.asarray(results[scale]["wigner"], dtype=float)
        eigen_times = np.asarray(results[scale]["eigen_times"], dtype=float)
        wigner_finite = wigner[np.isfinite(wigner)]
        eigen_finite = eigen_times[np.isfinite(eigen_times)]
        wigner_quantiles[f"wigner_{scale:.2f}_quantiles"] = np.quantile(
            wigner_finite, [0.0, 0.25, 0.50, 0.75, 1.0]
        ) if wigner_finite.size else np.full(5, np.nan)
        wigner_quantiles[f"eigen_times_{scale:.2f}_quantiles"] = np.quantile(
            eigen_finite, [0.0, 0.25, 0.50, 0.75, 1.0]
        ) if eigen_finite.size else np.full(5, np.nan)
        wigner_quantiles[f"wigner_{scale:.2f}_count"] = np.asarray(wigner_finite.size)
        wigner_quantiles[f"eigen_times_{scale:.2f}_count"] = np.asarray(eigen_finite.size)
        if wigner_finite.size:
            wigner_kruskal_samples.append(wigner_finite)

    reference_wigner = np.asarray(results[scales[0]]["wigner"], dtype=float)
    reference_wigner = reference_wigner[np.isfinite(reference_wigner)]

    for scale in scales:
        current_wigner = np.asarray(results[scale]["wigner"], dtype=float)
        current_wigner = current_wigner[np.isfinite(current_wigner)]
        if scale == 0.0:
            ks_statistic, ks_pvalue = np.nan, np.nan
        elif reference_wigner.size and current_wigner.size:
            ks_statistic, ks_pvalue = stats.ks_2samp(reference_wigner, current_wigner)
        else:
            ks_statistic, ks_pvalue = np.nan, np.nan
        wigner_ks_against_reference[f"wigner_ks_{scale:.2f}_statistic"] = np.asarray(ks_statistic)
        wigner_ks_against_reference[f"wigner_ks_{scale:.2f}_pvalue"] = np.asarray(ks_pvalue)

    kruskal_statistic, kruskal_pvalue = (
        stats.kruskal(*wigner_kruskal_samples)
        if len(wigner_kruskal_samples) > 1 else (np.nan, np.nan)
    )
    wigner_ks_against_reference["wigner_kruskal_statistic"] = np.asarray(kruskal_statistic)
    wigner_ks_against_reference["wigner_kruskal_pvalue"] = np.asarray(kruskal_pvalue)

    output.update(wigner_quantiles)
    output.update(wigner_ks_against_reference)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    np.savez(DATA_DIR / "sensitivity_validation.npz", **output)
    for row, scale in zip(transmission_sensitivity, scales[1:]):
        print(f"Escala {scale:.2f}: sensibilidade média T={np.nanmean(row):.3e}")
    print("Dados: data/sensitivity_validation.npz")


if __name__ == "__main__":
    main()
