#!/usr/bin/env python3
"""Calcula os espectros fechados das geometrias de floco de neve.

Referências: Hamiltoniano R1--R2 e diagonalização R23--R26 do
DOCS/Report.md. Este script realiza apenas cálculo e escrita em NPZ.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import kwant
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"


def sector_eigenvalues(
    hamiltonian: np.ndarray,
    tags: list[tuple[int, int]],
    symmetry_name: str,
) -> dict[str, np.ndarray]:
    """Diagonaliza H nos setores ± de uma reflexão espacial, com base em R23--R27."""
    if symmetry_name == "reflection_x":
        def transform(tag: tuple[int, int]) -> tuple[int, int]:
            return (-tag[0], tag[1])
    elif symmetry_name == "reflection_y":
        def transform(tag: tuple[int, int]) -> tuple[int, int]:
            return (tag[0], -tag[1])
    else:
        raise ValueError(f"Setor não suportado: {symmetry_name}")

    positions = {tag: index for index, tag in enumerate(tags)}
    if any(transform(tag) not in positions for tag in tags):
        return {}

    permutation = np.asarray([positions[transform(tag)] for tag in tags], dtype=int)
    if not np.array_equal(hamiltonian, hamiltonian[permutation][:, permutation].conj().T):
        return {}

    even_columns: list[np.ndarray] = []
    odd_columns: list[np.ndarray] = []
    used: set[int] = set()
    dimension = hamiltonian.shape[0]

    for index, tag in enumerate(tags):
        if index in used:
            continue
        partner = positions[transform(tag)]
        if partner == index:
            even_columns.append(np.eye(dimension)[:, index])
            used.add(index)
        else:
            even = np.zeros(dimension, dtype=float)
            odd = np.zeros(dimension, dtype=float)
            even[[index, partner]] = 1.0 / np.sqrt(2.0)
            odd[index] = 1.0 / np.sqrt(2.0)
            odd[partner] = -1.0 / np.sqrt(2.0)
            even_columns.append(even)
            odd_columns.append(odd)
            used.update((index, partner))

    sectors: dict[str, np.ndarray] = {}
    for label, columns in (("even", even_columns), ("odd", odd_columns)):
        if not columns:
            continue
        basis = np.column_stack(columns)
        block = basis.T @ hamiltonian @ basis
        sectors[f"{symmetry_name}_{label}"] = np.linalg.eigvalsh(block)
    return sectors


def spectrum_from_mask(mask: np.ndarray, count: int) -> tuple[np.ndarray, np.ndarray, dict[str, np.ndarray]]:
    """Constrói o Hamiltoniano fechado e calcula os menores valores pela Eq. R23."""
    lattice = kwant.lattice.square(norbs=1)
    height, width = mask.shape
    system = kwant.Builder()

    def in_cavity(pos):
        mx = int(pos[0] + width // 2)
        my = int(pos[1] + height // 2)
        return 0 <= mx < width and 0 <= my < height and bool(mask[my, mx])

    active_y, active_x = np.nonzero(mask)
    if active_x.size == 0:
        raise ValueError("Máscara vazia")
    start = (int(active_x[len(active_x) // 2]) - width // 2,
             int(active_y[len(active_y) // 2]) - height // 2)
    system[lattice.shape(in_cavity, start)] = 0.0
    system[lattice.neighbors()] = -1.0

    finalized = system.finalized()
    hamiltonian = finalized.hamiltonian_submatrix()
    eigenvalues, eigenvectors = np.linalg.eigh(hamiltonian)
    count = eigenvalues.size if count <= 0 else min(count, eigenvalues.size)
    sectors: dict[str, np.ndarray] = {}
    tags = [tuple(finalized.sites[index].tag) for index in range(len(finalized.sites))]
    sectors.update(sector_eigenvalues(hamiltonian, tags, "reflection_x"))
    sectors.update(sector_eigenvalues(hamiltonian, tags, "reflection_y"))
    return eigenvalues[:count], eigenvectors[:, :count], sectors


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=0,
                        help="Número de menores níveis; 0 mantém o espectro completo")
    args = parser.parse_args()

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with np.load(DATA_DIR / "geometries.npz") as geometry:
        eigenvalues, eigenvectors, sectors = spectrum_from_mask(
            geometry["mask"], args.count
        )
        np.savez(
            DATA_DIR / "spectrum_deformed.npz",
            eigenvalues=eigenvalues,
            eigenvectors=eigenvectors,
            spacing=np.diff(eigenvalues),
            geometry=np.asarray("deformed"),
            sector_names=np.asarray(list(sectors), dtype=str),
            **{name: values for name, values in sectors.items()},
        )
        if sectors:
            print("Setores espectrais salvo em data/spectrum_deformed.npz")
        else:
            print("Espectro salvo sem setores: geometria não possui reflexão exata")


if __name__ == "__main__":
    main()
