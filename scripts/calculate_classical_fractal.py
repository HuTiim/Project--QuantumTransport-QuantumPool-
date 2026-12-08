"""Gera um fractal clássico por sensibilidade a condições iniciais.

Cada pixel recebe o número de impactos atingidos antes de atingir o máximo
especificado. A visualização representa um mapa de escapamento/condições
iniciais da cavidade, correspondente às Eqs. R34--R36 do DOCS/Report.md.
Não gera gráficos; os dados são salvo em `data/classical_fractal.npz`.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from calculate_classical_chaos import initialize_trajectory, mask_boundary_segments, propagate


ROOT = Path(__file__).resolve().parents[1]
GEOMETRY_PATH = ROOT / "data" / "svg_geometries.npz"
OUTPUT_PATH = ROOT / "data" / "classical_fractal.npz"


def main() -> None:
    """Calcula o mapa fractal de tempo de permanência clássica."""
    with np.load(GEOMETRY_PATH, allow_pickle=False) as data:
        mask = data["mask"].astype(bool)

    points, segments = mask_boundary_segments(mask)
    rng = np.random.default_rng(20261208)

    escape_time = np.zeros(mask.shape, dtype=np.int32)
    angular_code = np.zeros(mask.shape, dtype=float)

    resolution = 60
    step_rows = np.linspace(0.5, mask.shape[0] - 0.5, resolution)
    step_cols = np.linspace(0.5, mask.shape[1] - 0.5, resolution)

    for row_index, row_position in enumerate(step_rows):
        row = int(round(row_position - 0.5))
        if row < 0 or row >= mask.shape[0]:
            continue

        for col_index, col_position in enumerate(step_cols):
            col = int(round(col_position - 0.5))
            if col < 0 or col >= mask.shape[1] or not mask[row, col]:
                escape_time[row, col] = -1
                angular_code[row, col] = np.nan
                continue

            position = np.array([col_position, row_position], dtype=float)
            angle = (col_index / (resolution - 1)) * 2.0 * np.pi
            angle += (row_index / (resolution - 1)) * 0.37
            velocity = np.array([np.cos(angle), np.sin(angle)], dtype=float)

            position, velocity, impacts, directions = propagate(
                mask,
                segments,
                position,
                velocity,
                max_bounces=120,
            )

            escape_time[row, col] = len(impacts)
            angular_code[row, col] = angle

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    np.savez(
        OUTPUT_PATH,
        mask=mask,
        escape_time=escape_time,
        angular_code=angular_code,
        boundary_points=points,
        resolution=np.asarray(resolution, dtype=np.int64),
        seed=np.asarray(20261208, dtype=np.int64),
        max_bounces=np.asarray(120, dtype=np.int64),
    )

    valid = escape_time[escape_time >= 0]
    print(f"Fractal clássico salvo em {OUTPUT_PATH.relative_to(ROOT)}")
    print(f"Pixels internos: {len(valid)}")
    print(f"Tempo mínimo/máximo: {valid.min()}/{valid.max()}")


if __name__ == "__main__":
    main()
