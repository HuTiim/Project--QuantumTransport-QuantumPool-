#!/usr/bin/env python3
"""Constrói exclusivamente o floco de neve deformado em Kwant.

Referências: contorno R3--R6, lattice R7, terminais R8--R9 do
DOCS/Report.md. Este script realiza apenas cálculo numérico e escrita de dados.
"""

from __future__ import annotations

import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import kwant
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SVG_PATH = ROOT / "figures" / "inomeado.svg"
DATA_DIR = ROOT / "data"

TERMINAL_NAMES = tuple(f"terminal_{index}" for index in range(1, 17))
LEAD_COUNT = 16
SOURCE_ROLE = "source"
GROUND_ROLE = "ground"


def _rotate_point(point: np.ndarray, angle_deg: float) -> np.ndarray:
    """Aplica uma rotação 2D em torno da origem, conforme o SVG."""
    angle = math.radians(angle_deg)
    rotation = np.array(
        [[math.cos(angle), -math.sin(angle)],
         [math.sin(angle), math.cos(angle)]],
        dtype=float,
    )
    return rotation @ point


def parse_svg_rects(svg_path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Extrai centros, dimensões e orientações dos terminais azuis (Eqs. R8--R9)."""
    root = ET.parse(svg_path).getroot()
    ns = {"svg": "http://www.w3.org/2000/svg"}
    viewbox = tuple(map(float, root.attrib["viewBox"].split()))

    terminals: list[np.ndarray] = []
    dimensions: list[np.ndarray] = []
    angles: list[float] = []

    for rect in root.findall(".//svg:rect", ns):
        style = rect.attrib.get("style", "")
        if "#0000ff" not in style.lower() and "blue" not in style.lower():
            continue

        x = float(rect.attrib["x"])
        y = float(rect.attrib["y"])
        width = float(rect.attrib["width"])
        height = float(rect.attrib["height"])
        angle = 0.0

        transform = rect.attrib.get("transform", "")
        match = re.search(r"rotate\(([-+0-9.eE]+)", transform)
        if match:
            angle = float(match.group(1))

        if angle:
            center_before = np.array([x + width / 2.0, y + height / 2.0])
            center = _rotate_point(center_before, angle)
        else:
            center = np.array([x + width / 2.0, y + height / 2.0])

        terminals.append(center)
        dimensions.append(np.array([width, height]))
        angles.append(angle)

    if len(terminals) != 3:
        raise ValueError(f"Esperados 3 terminais azuis; encontrados {len(terminals)}")

    return (
        np.asarray(terminals, dtype=float),
        np.asarray(viewbox, dtype=float),
        np.asarray(dimensions, dtype=float),
        np.asarray(angles, dtype=float),
    )


def _flatten_svg_path(d: str, samples_per_segment: int = 16) -> np.ndarray:
    """Converte os comandos M/L/C/Z relevantes do SVG em vértices amostrados."""
    command_tokens = re.findall(
        r"[MLHVCSQTAZmlhvcsqtaz]|[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]\d+)?",
        d,
    )

    points: list[np.ndarray] = []
    current = np.zeros(2, dtype=float)
    subpath_start = np.zeros(2, dtype=float)
    command = None
    index = 0

    def read_numbers(count: int) -> list[float]:
        nonlocal index
        values: list[float] = []
        while len(values) < count and index < len(command_tokens):
            token = command_tokens[index]
            if re.fullmatch(r"[MLHVCSQTAZmlhvcsqtaz]", token):
                break
            values.append(float(token))
            index += 1
        return values

    while index < len(command_tokens):
        token = command_tokens[index]
        if re.fullmatch(r"[MLHVCSQTAZmlhvcsqtaz]", token):
            command = token
            index += 1
            continue

        if command is None:
            raise ValueError("Dados SVG sem comando inicial")

        relative = command.islower()
        letter = command.upper()

        if letter == "M":
            values = read_numbers(2)
            if len(values) != 2:
                break
            delta = np.asarray(values, dtype=float)
            current = subpath_start = current + delta if relative else delta
            points.append(current.copy())
            command = "l" if relative else "L"

        elif letter == "L":
            values = read_numbers(2)
            if len(values) != 2:
                break
            delta = np.asarray(values, dtype=float)
            current = current + delta if relative else delta
            points.append(current.copy())

        elif letter == "C":
            values = read_numbers(6)
            if len(values) != 6:
                break
            if relative:
                raw = np.asarray(values, dtype=float).reshape(3, 2)
                control1 = current + raw[0]
                control2 = current + raw[1]
                end = current + raw[2]
            else:
                raw = np.asarray(values, dtype=float).reshape(3, 2)
                control1, control2, end = raw

            t = np.linspace(0.0, 1.0, samples_per_segment + 1)[1:, None]
            p0 = current
            cubic = (
                ((1.0 - t) ** 3) * p0
                + 3.0 * ((1.0 - t) ** 2) * t * control1
                + 3.0 * (1.0 - t) * (t ** 2) * control2
                + (t ** 3) * end
            )
            points.extend(cubic)
            current = end

        elif letter == "Z":
            if np.linalg.norm(current - subpath_start) > 1e-12:
                points.append(subpath_start.copy())
            break

        else:
            raise ValueError(f"Comando SVG não suportado nesta etapa: {letter}")

    if not points:
        raise ValueError("O contorno SVG não produziu vértices")
    return np.asarray(points, dtype=float)


def parse_svg_contour(svg_path: Path) -> np.ndarray:
    """Extrai o contorno preto principal do SVG e o amostra em pontos."""
    root = ET.parse(svg_path).getroot()
    ns = {"svg": "http://www.w3.org/2000/svg"}

    for path in root.findall(".//svg:path", ns):
        d = path.attrib.get("d")
        style = path.attrib.get("style", "")
        if d and "stroke:#000000" in style:
            return _flatten_svg_path(d)

    raise ValueError("Contorno preto não encontrado em inomeado.svg")


def normalize_points(points: np.ndarray, viewbox: np.ndarray) -> np.ndarray:
    """Normaliza coordenadas para [0,1] e inverte o eixo vertical do SVG."""
    _, _, width, height = viewbox
    normalized = np.empty_like(points, dtype=float)
    normalized[:, 0] = points[:, 0] / width
    normalized[:, 1] = 1.0 - points[:, 1] / height
    return normalized


def point_in_polygon(points: np.ndarray, polygon: np.ndarray) -> np.ndarray:
    """Testa quais pontos da lattice estão dentro do contorno fechado."""
    px = points[:, 0]
    py = points[:, 1]
    x = polygon[:, 0]
    y = polygon[:, 1]
    x_next = np.roll(x, -1)
    y_next = np.roll(y, -1)

    crossing_x = np.empty((polygon.shape[0], points.shape[0]), dtype=float)
    for edge in range(polygon.shape[0]):
        dy = y_next[edge] - y[edge]
        if abs(dy) < 1e-12:
            crossing_x[edge] = np.inf
        else:
            crossing_x[edge] = x[edge] + (py - y[edge]) * (x_next[edge] - x[edge]) / dy

    crosses = ((y[:, None] > py[None, :]) != (y_next[:, None] > py[None, :]))
    inside = np.sum(crosses & (px[None, :] < crossing_x), axis=0) % 2 == 1
    return inside


def smooth_contour(deformed: np.ndarray, n_harmonics: int = 7) -> np.ndarray:
    """Produz o contorno regular suavizando harmônicos da deformação (Eqs. R3--R5)."""
    center = deformed.mean(axis=0)
    dx = deformed[:, 0] - center[0]
    dy = deformed[:, 1] - center[1]
    angle = np.arctan2(dy, dx)
    radius = np.hypot(dx, dy)

    order = np.argsort(angle)
    angle = angle[order]
    radius = radius[order]

    angle_full = np.concatenate((angle - 2.0 * math.pi, angle, angle + 2.0 * math.pi))
    radius_full = np.concatenate((radius, radius, radius))

    sample_angle = np.linspace(-math.pi, math.pi, 721, endpoint=False)
    smooth_radius = np.interp(sample_angle, angle_full, radius_full)

    coefficients = np.fft.rfft(smooth_radius)
    coefficients[n_harmonics + 1:] = 0.0
    coefficients[1:n_harmonics + 1] *= 0.30
    smooth_radius = np.fft.irfft(coefficients, n=sample_angle.size)

    contour = np.column_stack(
        (center[0] + smooth_radius * np.cos(sample_angle),
         center[1] + smooth_radius * np.sin(sample_angle))
    )
    return contour


def contour_to_lattice(contour: np.ndarray, lattice_size: tuple[int, int]) -> np.ndarray:
    """Escala coordenadas normalizadas para os índices inteiros da lattice."""
    width, height = lattice_size
    return np.column_stack(
        (contour[:, 0] * (width - 1), contour[:, 1] * (height - 1))
    )


def make_kwant_cavity(contour_lattice: np.ndarray, lattice_size: tuple[int, int]):
    """Cria o sistema de cavidade quadrada em Kwant pela Eq. R2 do relatório."""
    lattice = kwant.lattice.square(norbs=1)
    builder = kwant.Builder()
    width, height = lattice_size

    xs, ys = np.meshgrid(np.arange(width), np.arange(height), indexing="xy")
    lattice_points = np.column_stack((xs.ravel(), ys.ravel()))
    offsets = np.array([-width // 2, -height // 2], dtype=int)
    points = lattice_points + offsets

    selected = point_in_polygon(lattice_points, contour_lattice)

    def in_cavity(pos):
        mx = int(pos[0] + width // 2)
        my = int(pos[1] + height // 2)
        if 0 <= mx < width and 0 <= my < height:
            index = my * width + mx
            return bool(selected[index])
        return False

    active_indices = np.flatnonzero(selected)
    if active_indices.size == 0:
        raise ValueError("O contorno não contém sítios da lattice")
    index = int(active_indices[len(active_indices) // 2])
    start_x = int(lattice_points[index, 0])
    start_y = int(lattice_points[index, 1])

    center = (start_x - width // 2, start_y - height // 2)
    builder[lattice.shape(in_cavity, center)] = 0.0
    builder[lattice.neighbors()] = -1.0

    return builder, lattice, selected.reshape((height, width)), points


def write_geometry_svg(output_path: Path, regular: np.ndarray, deformed: np.ndarray,
                       terminals: np.ndarray) -> None:
    """Exporta contornos e terminais normalizados em formato SVG."""

    def path_data(contour: np.ndarray) -> str:
        points = np.column_stack((contour[:, 0] * 400.0,
                                  (1.0 - contour[:, 1]) * 400.0))
        commands = [f"M {points[0, 0]:.3f} {points[0, 1]:.3f}"]
        commands.extend(f"L {x:.3f} {y:.3f}" for x, y in points[1:])
        commands.append("Z")
        return " ".join(commands)

    terminal_rects = []
    for x, y in terminals:
        terminal_rects.append(
            f'<rect x="{x * 400.0 - 7:.3f}" y="{(1.0 - y) * 400.0 - 3:.3f}" '
            'width="14" height="6" fill="#0000ff" stroke="#0000ff"/>'
        )

    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" '
        'viewBox="0 0 400 400">\n'
        '<rect width="400" height="400" fill="white"/>\n'
        f'<path d="{path_data(regular)}" fill="none" stroke="#111111" '
        'stroke-width="3"/>\n'
        f'<path d="{path_data(deformed)}" fill="none" stroke="#d62728" '
        'stroke-width="2" stroke-dasharray="6 4"/>\n'
        + "\n".join(terminal_rects)
        + "\n</svg>\n"
    )
    output_path.write_text(svg, encoding="utf-8")


def project_terminals_to_boundary(mask: np.ndarray, target_points: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Projeta os terminais sobre sítios físicos da borda (Eq. R9 do relatório)."""
    height, width = mask.shape
    ys, xs = np.indices(mask.shape)

    outside = np.zeros_like(mask, dtype=bool)
    outside[1:, :] |= ~mask[:-1, :]
    outside[:-1, :] |= ~mask[1:, :]
    outside[:, 1:] |= ~mask[:, :-1]
    outside[:, :-1] |= ~mask[:, 1:]
    boundary = mask & outside

    boundary_positions = np.column_stack((xs[boundary], ys[boundary]))
    projected: list[np.ndarray] = []
    normals: list[np.ndarray] = []

    for target in target_points:
        distances = np.sum((boundary_positions - target) ** 2, axis=1)
        point = boundary_positions[int(np.argmin(distances))]
        x, y = int(point[0]), int(point[1])
        projected.append(point.copy())

        normal = np.zeros(2, dtype=int)
        if x > 0 and not mask[y, x - 1]:
            normal[0] -= 1
        if x + 1 < width and not mask[y, x + 1]:
            normal[0] += 1
        if y > 0 and not mask[y - 1, x]:
            normal[1] -= 1
        if y + 1 < height and not mask[y + 1, x]:
            normal[1] += 1
        if normal.sum() == 0:
            normal = np.array([0, 1], dtype=int)
        normal = normal / max(np.linalg.norm(normal), 1.0)
        normals.append(normal)

    return np.asarray(projected, dtype=int), np.asarray(normals, dtype=float)


def snowflake_contour(n: int = 721) -> np.ndarray:
    """Gera o contorno principal deformado de floco de neve pelas Eqs. R3--R6."""
    theta = np.linspace(-math.pi, math.pi, n, endpoint=False)
    radius = 0.20 * (
        1.0
        + 0.55 * np.cos(6.0 * theta)
        + 0.22 * np.cos(18.0 * theta)
        + 0.12 * np.cos(24.0 * theta)
    )
    return np.column_stack((0.5 + radius * np.cos(theta),
                            0.5 + radius * np.sin(theta)))


def uniform_terminal_targets() -> np.ndarray:
    """Define seis leads uniformemente distribuídos a 60 graus pela Eq. R8."""
    angle = np.deg2rad(np.arange(16) * 22.5)
    radius = 0.25
    return np.column_stack((0.5 + radius * np.cos(angle),
                            0.5 + radius * np.sin(angle)))


def classify_terminal_roles(terminals: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Classifica os trÃªs leads Ã  esquerda como fontes e os da direita como aterrados."""
    source_indices = np.flatnonzero(terminals[:, 0] < 0.5)
    ground_indices = np.flatnonzero(terminals[:, 0] > 0.5)
    if source_indices.size != 3 or ground_indices.size != 3:
        raise ValueError("A geometria deve conter trÃªs leads Ã  esquerda e trÃªs Ã  direita")

    roles = np.full(terminals.shape[0], "", dtype="U8")
    roles[source_indices] = SOURCE_ROLE
    roles[ground_indices] = GROUND_ROLE
    return roles, source_indices, ground_indices


def parse_svg_rectangle(svg_path: Path) -> tuple[np.ndarray, np.ndarray]:
    """Extrai o retângulo branco da cavidade e o viewBox pelo SVG (Eqs. R7--R9)."""
    root = ET.parse(svg_path).getroot()
    ns = {"svg": "http://www.w3.org/2000/svg"}
    viewbox = np.asarray(tuple(map(float, root.attrib["viewBox"].split())), dtype=float)

    for rect in root.findall(".//svg:rect", ns):
        style = rect.attrib.get("style", "").lower()
        if "#ffffff" not in style and "white" not in style:
            continue
        x = float(rect.attrib["x"])
        y = float(rect.attrib["y"])
        width = float(rect.attrib["width"])
        height = float(rect.attrib["height"])
        return np.asarray((x, y, width, height), dtype=float), viewbox

    raise ValueError("Retângulo branco da cavidade não encontrado em inomeado.svg")


def parse_svg_domain_and_obstacles(svg_path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Extrai domínio, leads azuis e obstáculos pretos do SVG pelas Eqs. R7--R9."""
    root = ET.parse(svg_path).getroot()
    ns = {"svg": "http://www.w3.org/2000/svg"}
    viewbox = np.asarray(tuple(map(float, root.attrib["viewBox"].split())), dtype=float)

    _, _, view_width, view_height = viewbox

    domain_rect = None
    lead_rects: list[np.ndarray] = []
    obstacles: list[tuple[str, np.ndarray]] = []

    for rect in root.findall(".//svg:rect", ns):
        style = rect.attrib.get("style", "").lower()
        x = float(rect.attrib["x"])
        y = float(rect.attrib["y"])
        width = float(rect.attrib["width"])
        height = float(rect.attrib["height"])
        bounds = np.asarray([x, y, width, height], dtype=float)

        if "#ffffff" in style or "fill:white" in style:
            domain_rect = bounds
        elif "#0000ff" in style or "fill:blue" in style:
            lead_rects.append(bounds)
        elif "#000000" in style:
            obstacles.append(("rect", bounds))

    for ellipse in root.findall(".//svg:ellipse", ns):
        style = ellipse.attrib.get("style", "").lower()
        fill = ellipse.attrib.get("fill", "").lower()
        if "#000000" not in style and "#000000" not in fill:
            continue
        cx = float(ellipse.attrib["cx"])
        cy = float(ellipse.attrib["cy"])
        rx = float(ellipse.attrib["rx"])
        ry = float(ellipse.attrib["ry"])
        obstacles.append(("ellipse", np.asarray([cx, cy, rx, ry], dtype=float)))

    if domain_rect is None:
        raise ValueError("Retângulo branco da cavidade não encontrado em inomeado.svg")
    if not lead_rects:
        raise ValueError("Nenhum retângulo azul de lead encontrado em inomeado.svg")

    def normalize_rect(bounds: np.ndarray) -> np.ndarray:
        x, y, width, height = bounds
        return np.asarray([
            (x - viewbox[0]) / view_width,
            1.0 - (y + height - viewbox[1]) / view_height,
            width / view_width,
            height / view_height,
        ], dtype=float)

    domain_normalized = normalize_rect(domain_rect)
    leads_normalized = np.asarray([normalize_rect(bounds) for bounds in lead_rects], dtype=float)

    obstacles_normalized: list[tuple[str, np.ndarray]] = []
    for kind, values in obstacles:
        if kind == "ellipse":
            cx, cy, rx, ry = values
            obstacles_normalized.append((kind, np.asarray([
                (cx - viewbox[0]) / view_width,
                1.0 - (cy - viewbox[1]) / view_height,
                rx / view_width,
                ry / view_height,
            ], dtype=float)))
        else:
            obstacles_normalized.append((kind, normalize_rect(values)))

    return domain_normalized, leads_normalized, np.asarray(viewbox), obstacles_normalized


def identify_lead_geometry(
    domain: np.ndarray,
    lead_rectangles: np.ndarray,
    lattice_size: tuple[int, int],
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Identifica a interseção dos leads azuis com a borda esquerda ou direita pela Eq. R9."""
    width, height = lattice_size
    x0, y0, domain_width, domain_height = domain
    x1 = x0 + domain_width
    y1 = y0 + domain_height

    terminals_normalized: list[np.ndarray] = []
    terminals_lattice: list[np.ndarray] = []
    terminal_normals: list[np.ndarray] = []
    terminal_dimensions: list[np.ndarray] = []

    for lead in lead_rectangles:
        lx, ly, lead_width, lead_height = lead
        lx1 = lx + lead_width
        ly1 = ly + lead_height

        overlap_x0 = max(lx, x0)
        overlap_x1 = min(lx1, x1)
        overlap_y0 = max(ly, y0)
        overlap_y1 = min(ly1, y1)

        if overlap_x1 <= overlap_x0 or overlap_y1 <= overlap_y0:
            raise ValueError("Lead azul não intercepta o domínio retangular")

        overlap_width = overlap_x1 - overlap_x0
        overlap_height = overlap_y1 - overlap_y0
        overlap_center = np.asarray([
            overlap_x0 + overlap_width / 2.0,
            overlap_y0 + overlap_height / 2.0,
        ])

        if abs(overlap_x0 - x0) < 1e-12 or overlap_x1 <= x0:
            normal = np.asarray([-1.0, 0.0])
        elif abs(overlap_x1 - x1) < 1e-12 or overlap_x0 >= x1:
            normal = np.asarray([1.0, 0.0])
        elif overlap_width <= overlap_height:
            normal = np.asarray([-1.0, 0.0]) if overlap_center[0] < (x0 + x1) / 2.0 else np.asarray([1.0, 0.0])
        else:
            normal = np.asarray([0.0, -1.0]) if overlap_center[1] < (y0 + y1) / 2.0 else np.asarray([0.0, 1.0])

        lattice_point = np.rint(overlap_center * np.asarray([width - 1, height - 1])).astype(int)
        dimensions = np.asarray([
            overlap_width * (width - 1),
            overlap_height * (height - 1),
        ])

        terminals_normalized.append(overlap_center)
        terminals_lattice.append(lattice_point)
        terminal_normals.append(normal)
        terminal_dimensions.append(dimensions)

    return (
        np.asarray(terminals_normalized),
        np.asarray(terminals_lattice),
        np.asarray(terminal_normals),
        np.asarray(terminal_dimensions),
    )


def main(lattice_size: tuple[int, int] = (120, 120), deformation_scale: float = 1.0) -> None:
    """Constrói domínio, obstáculos e leads do SVG pelas Eqs. R2 e R7--R9."""
    del deformation_scale
    width, height = lattice_size
    if not SVG_PATH.exists():
        raise FileNotFoundError(f"SVG da geometria não encontrado: {SVG_PATH}")

    domain, lead_rectangles, viewbox, obstacles = parse_svg_domain_and_obstacles(SVG_PATH)
    x0, y0, domain_width, domain_height = domain
    x1 = x0 + domain_width
    y1 = y0 + domain_height

    x_pixels = np.rint(np.asarray([x0, x1]) * (width - 1)).astype(int)
    y_pixels = np.rint(np.asarray([y0, y1]) * (height - 1)).astype(int)
    x_start, x_end = np.clip([x_pixels.min(), x_pixels.max()], 0, width - 1)
    y_start, y_end = np.clip([y_pixels.min(), y_pixels.max()], 0, height - 1)

    cavity_mask = np.zeros((height, width), dtype=bool)
    cavity_mask[y_start:y_end + 1, x_start:x_end + 1] = True

    for kind, values in obstacles:
        if kind == "rect":
            ox, oy, ow, oh = values
            px0 = int(np.clip(np.rint(ox * (width - 1)), 0, width - 1))
            py0 = int(np.clip(np.rint(oy * (height - 1)), 0, height - 1))
            px1 = int(np.clip(np.rint((ox + ow) * (width - 1)), 0, width - 1))
            py1 = int(np.clip(np.rint((oy + oh) * (height - 1)), 0, height - 1))
            cavity_mask[py0:py1 + 1, px0:px1 + 1] = False
        elif kind == "ellipse":
            cx, cy, rx, ry = values
            px = np.arange(width)
            py = np.arange(height)
            xx = px[None, :] / (width - 1)
            yy = py[:, None] / (height - 1)
            ellipse_mask = (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2) <= 1.0
            cavity_mask &= ~ellipse_mask

    contour = np.asarray([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], dtype=float)

    terminals_normalized, terminal_lattice, terminal_normals, terminal_dimensions = identify_lead_geometry(
        domain, lead_rectangles, lattice_size
    )

    projected_terminals = []
    projected_normals = []
    for terminal, normal in zip(terminal_lattice, terminal_normals):
        projected, boundary_normals = project_terminals_to_boundary(cavity_mask, terminal.reshape(1, 2))
        projected_terminals.append(projected[0])
        projected_normals.append(normal)

    terminal_lattice = np.asarray(projected_terminals, dtype=int)
    terminal_normals = np.asarray(projected_normals, dtype=float)

    lead_count = terminal_lattice.shape[0]
    source_leads = np.flatnonzero(terminal_normals[:, 0] < 0)
    ground_leads = np.flatnonzero(terminal_normals[:, 0] > 0)
    neutral_leads = np.flatnonzero(np.abs(terminal_normals[:, 0]) == 0)

    lead_roles = np.full(lead_count, "neutral", dtype="U8")
    lead_roles[source_leads] = SOURCE_ROLE
    lead_roles[ground_leads] = GROUND_ROLE

    terminal_names = np.asarray([f"terminal_{index}" for index in range(1, lead_count + 1)])
    terminal_angles = np.asarray([
        180.0 if normal[0] < 0 else 0.0 if normal[0] > 0
        else 270.0 if normal[1] < 0 else 90.0
        for normal in terminal_normals
    ])

    lattice = kwant.lattice.square(norbs=1)
    cavity_builder = kwant.Builder()

    def in_cavity(pos):
        mx = int(pos[0] + width // 2)
        my = int(pos[1] + height // 2)
        return 0 <= mx < width and 0 <= my < height and bool(cavity_mask[my, mx])

    active_y, active_x = np.nonzero(cavity_mask)
    if active_x.size == 0:
        raise ValueError("O domínio do SVG não contém sítios após excluir obstáculos")
    start = (int(active_x[len(active_x) // 2]) - width // 2,
             int(active_y[len(active_y) // 2]) - height // 2)
    cavity_builder[lattice.shape(in_cavity, start)] = 0.0
    cavity_builder[lattice.neighbors()] = -1.0
    site_count = sum(1 for _ in cavity_builder.sites())

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    np.savez(
        DATA_DIR / "geometries.npz",
        contour=contour,
        mask=cavity_mask,
        terminals_normalized=terminals_normalized,
        terminals_lattice=terminal_lattice,
        terminal_normals=terminal_normals,
        terminal_names=terminal_names,
        lead_roles=lead_roles,
        source_leads=source_leads,
        ground_leads=ground_leads,
        terminal_dimensions=terminal_dimensions,
        terminal_angles=terminal_angles,
        lattice_size=np.asarray(lattice_size),
        lattice_vectors=np.asarray(lattice.prim_vecs),
        hopping=-1.0,
        onsite=0.0,
        deformation_scale=0.0,
        site_count=np.asarray(site_count),
        svg_path=np.asarray(str(SVG_PATH)),
        svg_viewbox=viewbox,
        leads_per_side=np.asarray([source_leads.size, ground_leads.size], dtype=int),
        neutral_leads=np.asarray(neutral_leads),
    )

    print(f"Lattice: {width} x {height}")
    print(f"Sítios ativos: {site_count}")
    print(f"Leads azuis: {lead_count}")
    print(f"Fontes à esquerda: {source_leads.tolist()}")
    print(f"Aterrados à direita: {ground_leads.tolist()}")
    print("Dados: data/geometries.npz")


if __name__ == "__main__":
    main()
