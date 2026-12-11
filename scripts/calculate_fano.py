"""Calcula o fator de Fano bidirecional da geometria lateral estabelecida.

O cálculo usa a matriz de espalhamento Kwant, a transmissão entre os dois
terminais e a definição bidirecional da Eq. R15a do DOCS/Report.md.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import kwant
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
GEOMETRY_PATH = ROOT / "data" / "svg_geometries.npz"
OUTPUT_PATH = ROOT / "data" / "fano_transport.npz"


def build_system() -> tuple[kwant.system.System, np.ndarray, np.ndarray]:
    """Constrói o sistema tight-binding com dois leads horizontais.

    Referências: Eqs. R7, R10, R12 e R13 do DOCS/Report.md.
    """
    with np.load(GEOMETRY_PATH, allow_pickle=False) as data:
        mask = data["mask"].astype(bool)
        left_sites = data["left_sites"].astype(int)
        right_sites = data["right_sites"].astype(int)

    lat = kwant.lattice.square(norbs=1)
    system = kwant.Builder()

    for row, col in np.argwhere(mask):
        system[lat(int(col), int(row))] = 0.0
    system[lat.neighbors()] = -1.0

    def make_horizontal_lead(contact_sites: np.ndarray, direction: int) -> kwant.Builder:
        rows = sorted(int(row) for row in np.unique(contact_sites[:, 0]))
        lead = kwant.Builder(kwant.TranslationalSymmetry((direction, 0)))
        for row in rows:
            lead[lat(0, row)] = 0.0
        lead[lat.neighbors()] = -1.0
        return lead

    def attach_side(contact_sites: np.ndarray, lead: kwant.Builder) -> None:
        rows = sorted(int(row) for row in np.unique(contact_sites[:, 0]))
        cols = sorted(int(col) for col in np.unique(contact_sites[:, 1]))
        if len(cols) != 1:
            raise RuntimeError("A interface lateral atual deve ter uma única coluna")
        origin = lat(cols[0], rows[len(rows) // 2])
        if origin not in system.sites():
            raise RuntimeError("O sítio de origem do lead não pertence à cavidade")
        system.attach_lead(lead, origin=origin)

    lead_left = make_horizontal_lead(left_sites, -1)
    lead_right = make_horizontal_lead(right_sites, 1)
    attach_side(left_sites, lead_left)
    attach_side(right_sites, lead_right)

    return system.finalized(), left_sites, right_sites


def fano_from_smatrix(smatrix: kwant.solvers.common.SMatrix, source: int, output: int) -> tuple[float, float, float]:
    """Calcula Fano por R15a e retorna transmissão, ruído e fator de Fano.

    Referência: Eq. R15a do DOCS/Report.md.
    """
    transmission = smatrix.submatrix(output, source)
    q = transmission.conj().T @ transmission
    tr_q = float(np.trace(q).real)
    tr_q_1_minus_q = float(np.trace(q @ (np.eye(q.shape[0]) - q)).real)
    if tr_q <= 1e-12:
        return tr_q, tr_q_1_minus_q, np.nan
    fano = tr_q_1_minus_q / tr_q
    return tr_q, tr_q_1_minus_q, fano


def calculate_fano(energy_min: float, energy_max: float, energy_count: int) -> dict[str, np.ndarray]:
    """Varre a energia e calcula Fano nos dois sentidos de transporte.

    A energia é adimensional por convenção $a=t=1$. Referências:
    Eqs. R13--R15 e R15a do DOCS/Report.md.
    """
    finalized, left_sites, right_sites = build_system()
    energies = np.linspace(energy_min, energy_max, energy_count)

    fano_lr = np.empty(energy_count, dtype=float)
    fano_rl = np.empty(energy_count, dtype=float)
    transmission_lr = np.empty(energy_count, dtype=float)
    transmission_rl = np.empty(energy_count, dtype=float)
    noise_lr = np.empty(energy_count, dtype=float)
    noise_rl = np.empty(energy_count, dtype=float)
    channels_left = np.empty(energy_count, dtype=int)
    channels_right = np.empty(energy_count, dtype=int)
    unitarity_error = np.empty(energy_count, dtype=float)

    for index, energy in enumerate(energies):
        smatrix = kwant.smatrix(finalized, energy)
        channels_left[index] = smatrix.num_propagating(0)
        channels_right[index] = smatrix.num_propagating(1)

        transmission_lr[index], noise_lr[index], fano_lr[index] = fano_from_smatrix(smatrix, 0, 1)
        transmission_rl[index], noise_rl[index], fano_rl[index] = fano_from_smatrix(smatrix, 1, 0)

        s = smatrix.data
        unitarity_error[index] = float(np.max(np.abs(s @ s.conj().T - np.eye(s.shape[0]))))

    fano_symmetric = 0.5 * (fano_lr + fano_rl)

    return {
        "energies": energies,
        "fano_lr": fano_lr,
        "fano_rl": fano_rl,
        "fano_symmetric": fano_symmetric,
        "transmission_lr": transmission_lr,
        "transmission_rl": transmission_rl,
        "noise_lr": noise_lr,
        "noise_rl": noise_rl,
        "channels_left": channels_left,
        "channels_right": channels_right,
        "unitarity_error": unitarity_error,
        "left_sites": left_sites,
        "right_sites": right_sites,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Calcula o fator de Fano bidirecional Kwant.")
    parser.add_argument("--energy-min", type=float, default=-1.8)
    parser.add_argument("--energy-max", type=float, default=1.8)
    parser.add_argument("--energies", type=int, default=401)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.energies < 2:
        raise ValueError("O número de energias deve ser pelo menos 2")

    results = calculate_fano(args.energy_min, args.energy_max, args.energies)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    np.savez(
        OUTPUT_PATH,
        **results,
        energy_min=np.asarray(args.energy_min),
        energy_max=np.asarray(args.energy_max),
        energy_count=np.asarray(args.energies, dtype=np.int64),
        hopping=np.asarray(-1.0),
        lead_model=np.asarray("square-horizontal"),
        source=np.asarray("Eq. R15a"),
    )

    finite = np.isfinite(results["fano_symmetric"])
    valid = finite & (results["unitarity_error"] < 1e-7)
    print(f"Dados salvos em {OUTPUT_PATH.relative_to(ROOT)}")
    print(f"Pontos de energia válidos: {int(valid.sum())}/{args.energies}")
    if valid.any():
        print(f"Fano simétrico médio (válido): {results['fano_symmetric'][valid].mean():.6f}")
        print(f"Fano simétrico mínimo/máximo: {results['fano_symmetric'][valid].min():.6f} / {results['fano_symmetric'][valid].max():.6f}")
    print(f"Erro máximo de unitividade: {results['unitarity_error'].max():.3e}")


if __name__ == "__main__":
    main()
