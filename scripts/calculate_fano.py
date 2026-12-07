#!/usr/bin/env python3
"""Calcula o fator de Fano do sistema bidirecional de dois terminais.

Referência: R15a do DOCS/Report.md, reduzida ao bloco entre terminal de
entrada e terminal de saída para uma cavidade com dois leads.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import kwant
import numpy as np

from calculate_local import make_system


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"


def transmission_block(scattering, output_leads: np.ndarray, input_leads: np.ndarray) -> np.ndarray:
    """Monta a matriz de transmissão entre dois grupos de contatos."""
    rows = []
    for output_lead in output_leads:
        blocks = [np.asarray(scattering.submatrix(int(output_lead), int(input_lead)))
                  for input_lead in input_leads]
        rows.append(np.hstack(blocks))
    return np.vstack(rows)


def fano_from_transmission(transmission: np.ndarray) -> tuple[float, float, np.ndarray]:
    """Calcula F e autovalores de t^dagger t pela Eq. R15a."""
    gram = transmission.conj().T @ transmission
    eigenvalues = np.clip(np.linalg.eigvalsh(gram).real, 0.0, 1.0)
    total = float(np.sum(eigenvalues))
    noise_weight = float(np.sum(eigenvalues * (1.0 - eigenvalues)))
    fano = noise_weight / total if total > 0.0 else np.nan
    return fano, total, eigenvalues


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--e-min", type=float, default=-1.8)
    parser.add_argument("--e-max", type=float, default=1.8)
    parser.add_argument("--energy-count", type=int, default=37)
    parser.add_argument("--lead-width", type=int, default=7)
    parser.add_argument("--alpha", type=float, default=0.75,
                        help="Hopping do lead de entrada: -alpha (saída permanece -1)")
    args = parser.parse_args()

    if args.alpha <= 0:
        raise ValueError("--alpha deve ser positivo")

    with np.load(DATA_DIR / "geometries.npz") as geometry:
        mask = geometry["mask"]
        terminals = geometry["terminals_lattice"]
        normals = geometry["terminal_normals"]

    if len(terminals) != 2:
        raise ValueError("O modelo atual exige exatamente dois terminais")

    source_leads = np.asarray([int(np.flatnonzero(normals[:, 0] < 0)[0])])
    ground_leads = np.asarray([int(np.flatnonzero(normals[:, 0] > 0)[0])])

    system, _ = make_system(mask, terminals, normals, args.lead_width, args.alpha)
    energies = np.linspace(args.e_min, args.e_max, args.energy_count)
    fano = np.full(energies.size, np.nan)
    total = np.full(energies.size, np.nan)
    noise_weight = np.full(energies.size, np.nan)
    eigenvalue_rows = []

    for energy_index, energy in enumerate(energies):
        try:
            scattering = kwant.smatrix(system, float(energy))
            transmission = transmission_block(scattering, ground_leads, source_leads)
            current_fano, current_total, eigenvalues = fano_from_transmission(transmission)
            fano[energy_index] = current_fano
            total[energy_index] = current_total
            noise_weight[energy_index] = current_fano * current_total
            eigenvalue_rows.append(eigenvalues)
        except Exception:
            eigenvalue_rows.append(np.empty(0))

    max_channels = max((row.size for row in eigenvalue_rows), default=0)
    eigenvalue_table = np.full((energies.size, max_channels), np.nan)
    channel_count = np.zeros(energies.size, dtype=int)
    for index, eigenvalues in enumerate(eigenvalue_rows):
        eigenvalue_table[index, :eigenvalues.size] = eigenvalues
        channel_count[index] = eigenvalues.size

    np.savez(
        DATA_DIR / "fano.npz", energies=energies, fano=fano,
        total_transmission=total, noise_weight=noise_weight,
        transmission_eigenvalues=eigenvalue_table, channel_count=channel_count,
        source_leads=source_leads, ground_leads=ground_leads,
        lead_width=np.asarray(args.lead_width), lattice_size=np.asarray(mask.shape),
        alpha=np.asarray(args.alpha),
    )
    print("Fator de Fano de dois terminais salvo em data/fano.npz")


if __name__ == "__main__":
    main()
