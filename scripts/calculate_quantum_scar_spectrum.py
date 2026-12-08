"""Calcula espectro fechado e candidatos a cicatrizes no bilhar SVG.

Utiliza o Hamiltoniano tight-binding da rede quadrada definido em R1--R2,
desenrola níveis pelas Eqs. R26--R26a e calcula concentração local para
identificar candidatos a cicatrizes. Este script não gera gráficos.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import eigsh
from scipy.stats import kstest


ROOT = Path(__file__).resolve().parents[1]
GEOMETRY_PATH = ROOT / "data" / "svg_geometries.npz"
OUTPUT_PATH = ROOT / "data" / "quantum_scar_spectrum.npz"


def build_hamiltonian(mask: np.ndarray) -> tuple[sparse.csr_matrix, np.ndarray, np.ndarray]:
    """Constrói H=tight-binding da cavidade fechada.

    Referência: Eqs. R1--R2 e R23--R24 do DOCS/Report.md.
    """
    rows, cols = np.where(mask)
    site_positions = np.column_stack((cols, rows))
    index = {(int(col), int(row)): i for i, (col, row) in enumerate(site_positions)}

    diagonals = []
    row_indices = []
    col_indices = []

    for (col, row), i in index.items():
        diagonals.append(i)
        row_indices.append(i)
        col_indices.append(i)

        for neighbor_col, neighbor_row in ((col + 1, row), (col, row + 1)):
            j = index.get((neighbor_col, neighbor_row))
            if j is not None:
                row_indices.extend((i, j))
                col_indices.extend((j, i))
                diagonals.extend((i, j))

    hamiltonian = sparse.csr_matrix(
        (np.full(len(row_indices), -1.0), (row_indices, col_indices)),
        shape=(len(index), len(index)),
        dtype=float,
    )
    hamiltonian.setdiag(0.0)

    # O valor diagonal pode ser atribuído por uma matriz separada sem alterar a lattice.
    hamiltonian = sparse.csr_matrix(
        hamiltonian + sparse.diags(np.zeros(len(index), dtype=float), format="csr")
    )

    return hamiltonian, site_positions, np.asarray(diagonals, dtype=np.int64)


def unfolded_spacings(eigenvalues: np.ndarray, degree: int = 5, edge_fraction: float = 0.12) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Desenrola o espectro por ajuste polinomial cumulativo.

    Referência: Eq. R26a do DOCS/Report.md.
    """
    count = len(eigenvalues)
    if count < 20:
        return eigenvalues, np.diff(eigenvalues), np.array([])

    start = int(edge_fraction * count)
    stop = count - start
    training = eigenvalues[start:stop]

    cumulative = np.arange(start, stop, dtype=float)
    polynomial = np.polyfit(training, cumulative, deg=degree)
    cumulative_fit = np.polyval(polynomial, eigenvalues)

    unfolded = np.diff(cumulative_fit)
    unfolded = unfolded[np.isfinite(unfolded) & (unfolded > 0)]

    if len(unfolded):
        unfolded /= unfolded.mean()

    ratios = np.array([
        min(unfolded[i], unfolded[i + 1]) / max(unfolded[i], unfolded[i + 1])
        for i in range(len(unfolded) - 1)
        if unfolded[i] > 0 and unfolded[i + 1] > 0
    ], dtype=float)

    return eigenvalues, unfolded, ratios


def calculate_scar_metrics(mask: np.ndarray, eigenvectors: np.ndarray, site_positions: np.ndarray, subset: int = 160) -> dict[str, np.ndarray]:
    """Calcula concentração, assimetria e suporte espacial candidatos a cicatrizes.

    Referência: Eqs. R16--R19 do DOCS/Report.md.
    """
    count = min(subset, eigenvectors.shape[1])
    concentration = np.empty(count, dtype=float)
    participation = np.empty(count, dtype=float)
    left_right = np.empty(count, dtype=float)
    top_bottom = np.empty(count, dtype=float)

    center_col = (site_positions[:, 0].min() + site_positions[:, 0].max()) / 2.0
    center_row = (site_positions[:, 1].min() + site_positions[:, 1].max()) / 2.0

    for index in range(count):
        density = np.abs(eigenvectors[:, index]) ** 2
        total = density.sum()
        concentration[index] = float(np.sum(density ** 2) / (total ** 2 + 1e-15))
        participation[index] = float(total ** 2 / (np.sum(density ** 2) + 1e-15))

        left_right[index] = float(
            np.sum(density[site_positions[:, 0] < center_col])
            - np.sum(density[site_positions[:, 0] >= center_col])
        )
        top_bottom[index] = float(
            np.sum(density[site_positions[:, 1] < center_row])
            - np.sum(density[site_positions[:, 1] >= center_row])
        )

    scar_rank = concentration / (1.0 + 0.5 * np.abs(left_right) + 0.5 * np.abs(top_bottom))

    return {
        "concentration": concentration,
        "participation": participation,
        "left_right": left_right,
        "top_bottom": top_bottom,
        "scar_rank": scar_rank,
    }


def main() -> None:
    """Resolve o espectro fechado e salva níveis e métricas de cicatriz."""
    with np.load(GEOMETRY_PATH, allow_pickle=False) as data:
        mask = data["mask"].astype(bool)

    hamiltonian, site_positions, _ = build_hamiltonian(mask)
    hamiltonian = hamiltonian.tocsr()

    requested = min(1200, hamiltonian.shape[0] - 2)
    eigenvalues, eigenvectors = eigsh(hamiltonian, k=requested, which="BE", tol=1e-10)
    order = np.argsort(eigenvalues)
    eigenvalues = eigenvalues[order]
    eigenvectors = eigenvectors[:, order]

    _, unfolded, ratios = unfolded_spacings(eigenvalues)
    metrics = calculate_scar_metrics(mask, eigenvectors, site_positions)

    candidate_count = min(40, len(metrics["scar_rank"]))
    candidate_indices = np.argsort(metrics["scar_rank"])[-candidate_count:]

    poisson_test = kstest(ratios, lambda r: 1.0 - np.exp(-r))
    goe_test = kstest(ratios, lambda r: 1.0 - np.exp(-(np.pi / 4.0) * r ** 2))

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    np.savez(
        OUTPUT_PATH,
        eigenvalues=eigenvalues,
        eigenvectors=eigenvectors[:, : min(160, eigenvectors.shape[1])],
        site_positions=site_positions,
        unfolded=unfolded,
        ratios=ratios,
        concentration=metrics["concentration"],
        participation=metrics["participation"],
        left_right=metrics["left_right"],
        top_bottom=metrics["top_bottom"],
        scar_rank=metrics["scar_rank"],
        candidate_indices=candidate_indices,
        poisson_test_statistic=poisson_test.statistic,
        poisson_test_p_value=poisson_test.pvalue,
        goe_test_statistic=goe_test.statistic,
        goe_test_p_value=goe_test.pvalue,
    )

    print(f"Espectro salvo em {OUTPUT_PATH.relative_to(ROOT)}")
    print(f"Níveis resolvidos: {len(eigenvalues)}")
    print(f"Razões NNS no espectro desenrolado: {len(ratios)}")
    print(f"Teste de Poisson: estatística={poisson_test.statistic}, p-valor={poisson_test.pvalue}")
    print(f"Teste GOE: estatística={goe_test.statistic}, p-valor={goe_test.pvalue}")


if __name__ == "__main__":
    main()
