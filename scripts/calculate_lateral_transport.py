"""Calcula transporte quântico nos dois leads horizontais laterais.

O script usa a máscara $100\times100$ de `data/svg_geometries.npz`, Kwant
semi-infinito e salva transmissão, modos, matriz S, densidade e fluxo em
`data/lateral_transport.npz`. Não realiza plotagem.

Referências: Eqs. R10--R22 do DOCS/Report.md.
"""

from __future__ import annotations

from pathlib import Path

import kwant
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
GEOMETRY_PATH = ROOT / "data" / "svg_geometries.npz"
OUTPUT_PATH = ROOT / "data" / "lateral_transport.npz"


def make_system(mask: np.ndarray, left_sites: np.ndarray, right_sites: np.ndarray):
    """Constrói a lattice fechada e adiciona dois leads horizontais.

    Referências: Eqs. R7--R10 do DOCS/Report.md.
    """
    lattice = kwant.lattice.square(norbs=1)
    system = kwant.Builder()

    for row, col in np.argwhere(mask):
        system[lattice(int(col), int(row))] = 0.0
    system[lattice.neighbors()] = -1.0

    def make_lead(sites: np.ndarray, direction: int) -> kwant.Builder:
        lead = kwant.Builder(kwant.TranslationalSymmetry((direction, 0)))
        for row in sorted(set(int(row) for row in sites[:, 0])):
            lead[lattice(0, row)] = 0.0
        lead[lattice.neighbors()] = -1.0
        return lead

    left_lead = make_lead(left_sites, -1)
    right_lead = make_lead(right_sites, 1)

    def attach(sites: np.ndarray, lead: kwant.Builder) -> None:
        candidates = [lattice(int(col), int(row)) for row, col in sites]
        candidates = [site for site in candidates if site in system.sites()]
        if not candidates:
            raise RuntimeError("Contato lateral não toca a cavidade")
        system.attach_lead(lead, origin=candidates[len(candidates) // 2])

    attach(left_sites, left_lead)
    attach(right_sites, right_lead)
    return system.finalized(), lattice


def main() -> None:
    """Calcula transporte lateral, densidade, correntes e unitividade."""
    with np.load(GEOMETRY_PATH, allow_pickle=False) as data:
        mask = data["mask"].astype(bool)
        left_sites = data["left_sites"]
        right_sites = data["right_sites"]

    system, lattice = make_system(mask, left_sites, right_sites)

    energies = np.linspace(-1.8, 1.8, 37)
    transmissions_12 = np.empty(len(energies), dtype=float)
    transmissions_21 = np.empty(len(energies), dtype=float)
    mode_counts = np.empty((len(energies), 2), dtype=int)
    unitarity_errors = np.empty(len(energies), dtype=float)

    densities_left = np.empty((len(energies), len(system.sites)), dtype=float)
    densities_right = np.empty((len(energies), len(system.sites)), dtype=float)

    link_currents = []
    divergences = []
    divergence_errors = np.empty(len(energies), dtype=float)

    left_integrated_current = np.empty(len(energies), dtype=float)

    for index, energy in enumerate(energies):
        scattering = kwant.smatrix(system, energy)
        lead0_out = len(scattering.lead_info[0].momenta)
        lead1_out = len(scattering.lead_info[1].momenta)
        scattering_matrix = np.block([
            [np.asarray(scattering.submatrix(0, 0)), np.asarray(scattering.submatrix(0, 1))],
            [np.asarray(scattering.submatrix(1, 0)), np.asarray(scattering.submatrix(1, 1))],
        ])

        transmissions_12[index] = np.sum(np.abs(scattering.submatrix(1, 0)) ** 2)
        transmissions_21[index] = np.sum(np.abs(scattering.submatrix(0, 1)) ** 2)
        mode_counts[index, 0] = len(scattering.lead_info[0].momenta)
        mode_counts[index, 1] = len(scattering.lead_info[1].momenta)

        unitarity_errors[index] = np.linalg.norm(
            scattering_matrix.conj().T @ scattering_matrix - np.eye(scattering_matrix.shape[0])
        )

        density_left = kwant.wave_function(system, energy)(0)
        density_right = kwant.wave_function(system, energy)(1)

        densities_left[index] = np.sum(np.abs(density_left) ** 2, axis=0)
        densities_right[index] = np.sum(np.abs(density_right) ** 2, axis=0)

        # Cálculo da densidade incidente pela esquerda e correntes nos links
        incoming_modes = kwant.wave_function(system, energy)(0)
        densities_left[index] = np.sum(np.abs(incoming_modes) ** 2, axis=0)

        current_operator = kwant.operator.Current(system)
        link_currents_by_energy = np.asarray([current_operator(mode) for mode in incoming_modes], dtype=float)
        edge_currents = np.sum(link_currents_by_energy, axis=0)

        divergence_by_site = np.zeros(len(system.sites), dtype=float)
        for edge_id, current_value in enumerate(edge_currents):
            if edge_id >= system.graph.num_edges:
                break
            tail = system.graph.tail(edge_id)
            head = system.graph.head(edge_id)
            divergence_by_site[tail] += float(current_value)
            divergence_by_site[head] -= float(current_value)

        interface_indices = set(int(i) for i in system.lead_interfaces[0])
        interface_indices.update(int(i) for i in system.lead_interfaces[1])
        bulk_divergence = divergence_by_site.copy()
        for interface_index in interface_indices:
            bulk_divergence[interface_index] = 0.0
        divergence_errors[index] = float(np.max(np.abs(bulk_divergence)))

        divergences.append(divergence_by_site)
        link_currents.append(edge_currents)
        left_integrated_current[index] = transmissions_12[index]

    link_currents_array = np.asarray(link_currents, dtype=float)
    divergences_array = np.asarray(divergences, dtype=float)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    np.savez(
        OUTPUT_PATH,
        energies=energies,
        transmissions_12=transmissions_12,
        transmissions_21=transmissions_21,
        mode_counts=mode_counts,
        unitarity_errors=unitarity_errors,
        densities_left=densities_left,
        densities_right=densities_right,
        left_sites=left_sites,
        right_sites=right_sites,
        link_currents=link_currents_array,
        divergences=divergences_array,
        left_integrated_current=left_integrated_current,
        divergence_errors=divergence_errors,
    )

    print(f"Transporte lateral salvo em {OUTPUT_PATH.relative_to(ROOT)}")
    print(f"Energia mínima/máxima: {energies.min():.3f}/{energies.max():.3f}")
    print(f"Erro máximo de unitividade: {unitarity_errors.max():.3e}")


if __name__ == "__main__":
    main()
