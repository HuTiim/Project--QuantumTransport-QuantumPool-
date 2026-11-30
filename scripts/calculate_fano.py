#!/usr/bin/env python3
"""Calcula o fator de Fano entre os grupos fonte e aterrados.

O numerador usa os autovalores de t^dagger t, onde t reune os canais que
saem dos tres leads fonte e chegam aos tres leads aterrados. Os dados sao
salvos em ``data/fano.npz``; este script nao gera graficos.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import kwant
import numpy as np

from calculate_local import make_system


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"


def transmission_block(
    scattering: kwant.solvers.common.SMatrix,
    output_leads: np.ndarray,
    input_leads: np.ndarray,
) -> np.ndarray:
    """Monta t com os canais dos leads de entrada para os de saida."""
    rows = []
    for output_lead in output_leads:
        blocks = [
            np.asarray(scattering.submatrix(int(output_lead), int(input_lead)))
            for input_lead in input_leads
        ]
        rows.append(np.hstack(blocks))
    return np.vstack(rows)


def fano_from_transmission(transmission: np.ndarray) -> tuple[float, float, np.ndarray]:
    """Calcula F, transmissao total e autovalores de t^dagger t."""
    gram = transmission.conj().T @ transmission
    eigenvalues = np.linalg.eigvalsh(gram).real
    eigenvalues = np.clip(eigenvalues, 0.0, 1.0)
    total_transmission = float(np.sum(eigenvalues))
    noise_weight = float(np.sum(eigenvalues * (1.0 - eigenvalues)))
    fano = noise_weight / total_transmission if total_transmission > 0.0 else np.nan
    return fano, total_transmission, eigenvalues


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--e-min", type=float, default=-1.8)
    parser.add_argument("--e-max", type=float, default=1.8)
    parser.add_argument("--energy-count", type=int, default=37)
    parser.add_argument("--lead-width", type=int, default=7)
    args = parser.parse_args()

    with np.load(DATA_DIR / "geometries.npz") as geometry:
        mask = geometry["mask"]
        terminals = geometry["terminals_lattice"]
        normals = geometry["terminal_normals"]
        source_leads = geometry["source_leads"]
        ground_leads = geometry["ground_leads"]

    system, _ = make_system(mask, terminals, normals, args.lead_width)
    energies = np.linspace(args.e_min, args.e_max, args.energy_count)
    fano = np.full(energies.size, np.nan, dtype=float)
    total_transmission = np.full(energies.size, np.nan, dtype=float)
    noise_weight = np.full(energies.size, np.nan, dtype=float)
    eigenvalue_rows: list[np.ndarray] = []

    for energy_index, energy in enumerate(energies):
        try:
            scattering = kwant.smatrix(system, float(energy))
            transmission = transmission_block(scattering, ground_leads, source_leads)
            current_fano, current_total, eigenvalues = fano_from_transmission(transmission)
            fano[energy_index] = current_fano
            total_transmission[energy_index] = current_total
            noise_weight[energy_index] = current_fano * current_total
            eigenvalue_rows.append(eigenvalues)
        except Exception:
            eigenvalue_rows.append(np.empty(0, dtype=float))

    max_channels = max((row.size for row in eigenvalue_rows), default=0)
    transmission_eigenvalues = np.full(
        (energies.size, max_channels), np.nan, dtype=float
    )
    channel_count = np.zeros(energies.size, dtype=int)
    for index, eigenvalues in enumerate(eigenvalue_rows):
        transmission_eigenvalues[index, :eigenvalues.size] = eigenvalues
        channel_count[index] = eigenvalues.size

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    np.savez(
        DATA_DIR / "fano.npz",
        energies=energies,
        fano=fano,
        total_transmission=total_transmission,
        noise_weight=noise_weight,
        transmission_eigenvalues=transmission_eigenvalues,
        channel_count=channel_count,
        source_leads=source_leads,
        ground_leads=ground_leads,
        lead_width=np.asarray(args.lead_width),
        lattice_size=np.asarray(mask.shape),
        geometry=np.asarray("deformed"),
    )
    print("Fator de Fano salvo em data/fano.npz")


if __name__ == "__main__":
    main()
