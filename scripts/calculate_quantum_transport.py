"""Calcula observáveis de transporte do bilhar quântico lateral.

Implementa a matriz de espalhamento, transmissão, condutância adimensional,
fator de Fano, canais propagantes e densidade/corrente locais. As referências
teóricas são R13--R22 do DOCS/Report.md.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import kwant
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
GEOMETRY_PATH = ROOT / "data" / "svg_geometries.npz"
OUTPUT_PATH = ROOT / "data" / "quantum_transport.npz"


def build_system() -> tuple[kwant.system.System, np.ndarray, np.ndarray]:
    """Constrói a cavidade aberta com leads horizontais laterais.

    Referências: Eqs. R7, R10, R13 e R14 do DOCS/Report.md.
    """
    with np.load(GEOMETRY_PATH, allow_pickle=False) as data:
        mask = data["mask"].astype(bool)
        left_sites = data["left_sites"].astype(int)
        right_sites = data["right_sites"].astype(int)

    lat = kwant.lattice.square(norbs=1)
    builder = kwant.Builder()

    for row, col in np.argwhere(mask):
        builder[lat(int(col), int(row))] = 0.0
    builder[lat.neighbors()] = -1.0

    def make_lead(contact_sites: np.ndarray, direction: int) -> kwant.Builder:
        rows = sorted(int(row) for row in np.unique(contact_sites[:, 0]))
        lead = kwant.Builder(kwant.TranslationalSymmetry((direction, 0)))
        for row in rows:
            lead[lat(0, row)] = 0.0
        lead[lat.neighbors()] = -1.0
        return lead

    def attach(contact_sites: np.ndarray, lead: kwant.Builder) -> None:
        rows = sorted(int(row) for row in np.unique(contact_sites[:, 0]))
        cols = sorted(int(col) for col in np.unique(contact_sites[:, 1]))
        origin = lat(cols[0], rows[len(rows) // 2])
        if origin not in builder.sites():
            raise RuntimeError("Contato não intercepta a cavidade")
        builder.attach_lead(lead, origin=origin)

    attach(left_sites, make_lead(left_sites, -1))
    attach(right_sites, make_lead(right_sites, 1))
    return builder.finalized(), left_sites, right_sites


def analyze_block(smatrix: kwant.solvers.common.SMatrix, source: int, output: int) -> tuple[float, float, float, np.ndarray]:
    """Extrai transmissão, ruído e canais próprios do bloco de transmissão.

    Referências: Eqs. R14 e R15a do DOCS/Report.md.
    """
    block = smatrix.submatrix(output, source)
    q = block.conj().T @ block
    eigenvalues = np.linalg.eigvalsh(q)
    eigenvalues = np.clip(eigenvalues.real, 0.0, 1.0)
    transmission = float(eigenvalues.sum())
    noise = float(np.sum(eigenvalues * (1.0 - eigenvalues)))
    fano = noise / transmission if transmission > 1e-12 else np.nan
    return transmission, noise, float(fano), eigenvalues


def calculate_transport(energy_min: float, energy_max: float, energy_count: int, map_count: int) -> dict[str, np.ndarray]:
    """Varre a energia e calcula transporte e mapas locais.

    Referências: Eqs. R13--R22 do DOCS/Report.md.
    """
    finalized, left_sites, right_sites = build_system()
    with np.load(GEOMETRY_PATH, allow_pickle=False) as geometry:
        mask = geometry["mask"].astype(bool)

    energies = np.linspace(energy_min, energy_max, energy_count)

    channels_left = np.empty(energy_count, dtype=int)
    channels_right = np.empty(energy_count, dtype=int)
    transmission_lr = np.empty(energy_count, dtype=float)
    transmission_rl = np.empty(energy_count, dtype=float)
    conductance_lr = np.empty(energy_count, dtype=float)
    conductance_rl = np.empty(energy_count, dtype=float)
    noise_lr = np.empty(energy_count, dtype=float)
    noise_rl = np.empty(energy_count, dtype=float)
    fano_lr = np.empty(energy_count, dtype=float)
    fano_rl = np.empty(energy_count, dtype=float)
    fano_symmetric = np.empty(energy_count, dtype=float)
    unitarity_error = np.empty(energy_count, dtype=float)

    site_count = len(finalized.sites)
    map_indices = np.unique(np.linspace(0, energy_count - 1, map_count, dtype=int))
    map_energies = energies[map_indices]
    density_lr = np.empty((len(map_indices), site_count), dtype=float)
    density_rl = np.empty((len(map_indices), site_count), dtype=float)
    edge_count = finalized.graph.num_edges
    current_lr = np.empty((len(map_indices), edge_count), dtype=float)
    current_rl = np.empty((len(map_indices), edge_count), dtype=float)
    site_coordinates = np.asarray([site.tag for site in finalized.sites], dtype=np.int64)
    edge_indices = np.asarray(list(finalized.graph), dtype=np.int64)
    edge_coordinates = site_coordinates[edge_indices]

    for index, energy in enumerate(energies):
        smatrix = kwant.smatrix(finalized, energy)
        channels_left[index] = smatrix.num_propagating(0)
        channels_right[index] = smatrix.num_propagating(1)

        transmission_lr[index], noise_lr[index], fano_lr[index], _ = analyze_block(smatrix, 0, 1)
        transmission_rl[index], noise_rl[index], fano_rl[index], _ = analyze_block(smatrix, 1, 0)
        conductance_lr[index] = transmission_lr[index]
        conductance_rl[index] = transmission_rl[index]
        fano_symmetric[index] = 0.5 * (fano_lr[index] + fano_rl[index])

        s = smatrix.data
        unitarity_error[index] = float(np.max(np.abs(s @ s.conj().T - np.eye(s.shape[0]))))

    wave_function = kwant.wave_function(finalized)

    for map_number, energy_index in enumerate(map_indices):
        energy = energies[energy_index]

        try:
            psi_left = kwant.wave_function(finalized, energy)(0)
            density_lr[map_number] = np.sum(np.abs(psi_left) ** 2, axis=0)
            current_operator = kwant.operator.Current(finalized)
            current_lr[map_number] = np.sum(
                np.asarray([current_operator(channel) for channel in psi_left]),
                axis=0,
            )
        except ValueError:
            density_lr[map_number].fill(0.0)
            current_lr[map_number].fill(0.0)

        try:
            psi_right = kwant.wave_function(finalized, energy)(1)
            density_rl[map_number] = np.sum(np.abs(psi_right) ** 2, axis=0)
            current_operator = kwant.operator.Current(finalized)
            current_rl[map_number] = np.sum(
                np.asarray([current_operator(channel) for channel in psi_right]),
                axis=0,
            )
        except ValueError:
            density_rl[map_number].fill(0.0)
            current_rl[map_number].fill(0.0)

    return {
        "energies": energies,
        "map_indices": map_indices,
        "map_energies": map_energies,
        "channels_left": channels_left,
        "channels_right": channels_right,
        "transmission_lr": transmission_lr,
        "transmission_rl": transmission_rl,
        "conductance_lr": conductance_lr,
        "conductance_rl": conductance_rl,
        "noise_lr": noise_lr,
        "noise_rl": noise_rl,
        "fano_lr": fano_lr,
        "fano_rl": fano_rl,
        "fano_symmetric": fano_symmetric,
        "unitarity_error": unitarity_error,
        "density_lr": density_lr,
        "density_rl": density_rl,
        "current_lr": current_lr,
        "current_rl": current_rl,
        "edge_coordinates": edge_coordinates,
        "site_coordinates": site_coordinates,
        "mask": np.asarray(mask),
        "left_sites": left_sites,
        "right_sites": right_sites,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Calcula transporte quântico lateral em Kwant")
    parser.add_argument("--energy-min", type=float, default=-1.8)
    parser.add_argument("--energy-max", type=float, default=1.8)
    parser.add_argument("--energies", type=int, default=401)
    parser.add_argument("--map-count", type=int, default=9)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.energies < 2:
        raise ValueError("O número de energias deve ser pelo menos 2")

    results = calculate_transport(args.energy_min, args.energy_max, args.energies, args.map_count)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    np.savez(
        OUTPUT_PATH,
        **results,
        energy_min=np.asarray(args.energy_min),
        energy_max=np.asarray(args.energy_max),
        energy_count=np.asarray(args.energies, dtype=np.int64),
        hopping=np.asarray(-1.0),
        lead_model=np.asarray("square-horizontal"),
    )

    valid = np.isfinite(results["fano_symmetric"] ) & (results["unitarity_error"] < 1e-7)
    print(f"Dados salvos em {OUTPUT_PATH.relative_to(ROOT)}")
    print(f"Pontos válidos: {valid.sum()}/{args.energies}")
    print(f"Erro máximo de unitividade: {results['unitarity_error'].max():.3e}")
    print(f"Transmissão LR média: {results['transmission_lr'][valid].mean():.6f}")
    print(f"Fano simétrico médio: {results['fano_symmetric'][valid].mean():.6f}")


if __name__ == "__main__":
    main()
