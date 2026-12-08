"""Calcula indicadores clássicos do bilhar reconstruído pela máscara SVG.

Implementa propagação especular em contorno rígido e o mapa de Poincaré
fronteira–fronteira. Os resultados correspondem às Eqs. R34--R36 do
`DOCS/Report.md`. Este script não gera gráficos; salva os dados em `.npz`.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
GEOMETRY_PATH = ROOT / "data" / "svg_geometries.npz"
OUTPUT_PATH = ROOT / "data" / "classical_chaos.npz"


def mask_boundary_segments(mask: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Extrai segmentos lineares da fronteira externa da máscara.

    Referência: Eq. R34 do DOCS/Report.md.
    """
    rows, cols = np.indices(mask.shape)
    interior_neighbors = np.pad(mask, 1, mode="constant").astype(bool)
    boundary = mask & ~(
        interior_neighbors[:-2, :-2]
        & interior_neighbors[:-2, 1:-1]
        & interior_neighbors[:-2, 2:]
        & interior_neighbors[1:-1, :-2]
        & interior_neighbors[1:-1, 2:]
        & interior_neighbors[2:, :-2]
        & interior_neighbors[2:, 1:-1]
        & interior_neighbors[2:, 2:] 
    )

    points = np.column_stack((cols[boundary].astype(float), rows[boundary].astype(float)))
    center = points.mean(axis=0)
    angles = np.arctan2(points[:, 1] - center[1], points[:, 0] - center[0])
    order = np.argsort(angles)
    points = points[order]

    # Remove a ordenação radial e cria uma curva fechada por vizinho angular.
    p0 = points
    p1 = np.vstack((points[1:], points[:1]))

    segments = np.column_stack((p0, p1))
    return p0, segments


def point_segment_distance(point: np.ndarray, segment: np.ndarray) -> tuple[float, np.ndarray]:
    """Calcula distância e projeção de um ponto sobre um segmento."""
    a = segment[:2]
    b = segment[2:]
    ab = b - a
    denominator = float(ab @ ab)
    if denominator == 0:
        return float(np.linalg.norm(point - a)), a
    t = float(np.clip((point - a) @ ab / denominator, 0.0, 1.0))
    closest = a + t * ab
    return float(np.linalg.norm(point - closest)), closest


def initialize_trajectory(mask: np.ndarray, rng: np.random.Generator, margin: float = 0.35) -> tuple[np.ndarray, np.ndarray]:
    """Escolhe uma posição interna aleatória e uma direção propagante.

    Referência: Eq. R34 do DOCS/Report.md.
    """
    rows, cols = np.where(mask)
    index = int(rng.integers(len(rows)))
    position = np.array([cols[index] + 0.5, rows[index] + 0.5], dtype=float)

    angle = float(rng.uniform(0.0, 2.0 * np.pi))
    velocity = np.array([np.cos(angle), np.sin(angle)], dtype=float)
    return position, velocity


def propagate(mask: np.ndarray, segments: np.ndarray, position: np.ndarray, velocity: np.ndarray, max_bounces: int = 250) -> tuple[np.ndarray, np.ndarray, list[np.ndarray], np.ndarray]:
    """Propaga uma trajetória com reflexão especular e retorna impactos.

    Referência: Eqs. R34 e R35 do DOCS/Report.md.
    """
    position = position.copy()
    velocity = velocity / np.linalg.norm(velocity)
    impacts: list[np.ndarray] = []
    directions = []

    for _ in range(max_bounces):
        best_t = np.inf
        best_segment = None

        for segment in segments:
            a = segment[:2]
            b = segment[2:]
            edge = b - a
            cross_re = velocity[0] * edge[1] - velocity[1] * edge[0]
            if abs(cross_re) < 1e-12:
                continue
            delta = a - position
            t = (delta[0] * edge[1] - delta[1] * edge[0]) / cross_re
            u = (delta[0] * velocity[1] - delta[1] * velocity[0]) / cross_re
            if t > 1e-7 and 0.0 <= u <= 1.0 and t < best_t:
                best_t = t
                best_segment = segment

        if best_segment is None:
            break

        hit = position + best_t * velocity
        tangent = best_segment[2:] - best_segment[:2]
        tangent /= np.linalg.norm(tangent)
        normal = np.array([-tangent[1], tangent[0]], dtype=float)
        if normal @ velocity > 0:
            normal = -normal

        velocity = velocity - 2.0 * (velocity @ normal) * normal
        velocity /= np.linalg.norm(velocity)
        position = hit + 1e-6 * velocity

        impacts.append(hit.copy())
        directions.append(velocity.copy())

    if not impacts:
        return position, velocity, impacts, np.empty((0, 2), dtype=float)

    return position, velocity, impacts, np.asarray(directions, dtype=float)


def poincare_boundary_map(impacts: list[np.ndarray], directions: list[np.ndarray], points: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Constrói mapa de fronteira $(s,p)$ usando os impactos consecutivos.

    Referência: Eq. R36 do DOCS/Report.md.
    """
    if len(impacts) < 2:
        return np.empty(0, dtype=float), np.empty(0, dtype=float)

    boundary_points = np.asarray(points, dtype=float)
    center = boundary_points.mean(axis=0)
    boundary_points = boundary_points - center

    angles = np.arctan2(boundary_points[:, 1], boundary_points[:, 0])
    order = np.argsort(angles)
    boundary_points = boundary_points[order]
    boundary_points = np.vstack((boundary_points, boundary_points[0]))

    lengths = np.linalg.norm(np.diff(boundary_points, axis=0), axis=1)
    cumulative = np.concatenate(([0.0], np.cumsum(lengths)))

    def arc_length(point: np.ndarray) -> float:
        distances = np.linalg.norm(boundary_points[:-1] - point + center, axis=1)
        index = int(np.argmin(distances))
        fraction = distances[index]
        return float(cumulative[index] + fraction)

    s_values = np.asarray([arc_length(point) for point in impacts], dtype=float)

    p_values = []
    for point, direction in zip(impacts, directions):
        distances = np.linalg.norm(boundary_points[:-1] - point + center, axis=1)
        index = int(np.argmin(distances))
        tangent_segment = boundary_points[index + 1] - boundary_points[index]
        tangent_segment /= np.linalg.norm(tangent_segment)
        p_values.append(float(direction @ tangent_segment))

    return s_values, np.asarray(p_values, dtype=float)


def estimate_lyapunov(mask: np.ndarray, segments: np.ndarray, rng: np.random.Generator, trajectories: int = 30, bounces: int = 100) -> tuple[np.ndarray, float]:
    """Estima divergência próxima em impactos sucessivos por renormalização.

    Referência: Eq. R35 do DOCS/Report.md.
    """
    local_exponents = np.empty(trajectories, dtype=float)

    for trajectory in range(trajectories):
        position, velocity = initialize_trajectory(mask, rng)
        perturbation = np.array([-velocity[1], velocity[0]], dtype=float) * 1e-5

        exponents = []
        for _ in range(bounces):
            position, velocity, impacts, _ = propagate(mask, segments, position, velocity, max_bounces=1)
            if len(impacts) == 0:
                break

            perturbed_position = position + perturbation
            perturbed_position, perturbed_velocity, perturbed_impacts, _ = propagate(mask, segments, perturbed_position, velocity + perturbation * 0.001, max_bounces=1)

            separation = np.linalg.norm(perturbed_position - position)
            if separation > 0:
                exponents.append(np.log(separation / 1e-5))
                perturbation = (perturbed_position - position) * (1e-5 / separation)

        local_exponents[trajectory] = float(np.mean(exponents)) if exponents else 0.0

    return local_exponents, float(local_exponents.mean())


def main() -> None:
    """Calcula o mapa de Poincaré clássico e salva o arquivo reprodutível."""
    with np.load(GEOMETRY_PATH, allow_pickle=False) as data:
        mask = data["mask"].astype(bool)

    points, segments = mask_boundary_segments(mask)
    rng = np.random.default_rng(20261208)

    all_s = []
    all_p = []
    trajectories = []

    for _ in range(180):
        position, velocity = initialize_trajectory(mask, rng)
        position, velocity, impacts, directions_data = propagate(mask, segments, position, velocity, max_bounces=300)

        if len(impacts) == 0:
            continue

        directions = directions_data[:, :2] if directions_data.ndim == 2 and directions_data.shape[1] >= 2 else []
        if len(directions) != len(impacts):
            directions = [velocity] * len(impacts)

        s_values, p_values = poincare_boundary_map(impacts, directions, points)
        all_s.append(s_values)
        all_p.append(p_values)

        if len(impacts) >= 2:
            trajectories.append(np.asarray(impacts, dtype=float))

    s = np.concatenate(all_s) if all_s else np.empty(0, dtype=float)
    p = np.concatenate(all_p) if all_p else np.empty(0, dtype=float)
    exponents, mean_exponent = estimate_lyapunov(mask, segments, rng)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    np.savez(
        OUTPUT_PATH,
        s=s,
        p=p,
        mask=mask,
        boundary_points=points,
        local_lyapunov=exponents,
        mean_lyapunov=np.asarray(mean_exponent, dtype=float),
        trajectories=np.asarray(trajectories, dtype=object),
        seed=np.asarray(20261208, dtype=np.int64),
    )

    print(f"Mapa clássico salvo em {OUTPUT_PATH.relative_to(ROOT)}")
    print(f"Pontos de Poincaré: {len(s)}")
    print(f"Expoente médio aproximado: {mean_exponent:.6e}")


if __name__ == "__main__":
    main()
