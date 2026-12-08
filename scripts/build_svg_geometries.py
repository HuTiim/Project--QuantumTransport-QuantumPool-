"""Reconstrói a geometria do bilhar a partir de `figures/inomeado.svg`.

Os sítios são mantidos somente dentro da região branca delimitada pelo contorno
preto. Os dois retângulos azuis fornecem a largura e a posição dos contatos;
no notebook Kwant, esses contatos tornam-se leads horizontais semi-infinitos.
As relações físicas seguem R7 e R9; a banda discreta do lead segue R10 em
`DOCS/Report.md`.
"""

from __future__ import annotations

from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SVG_PATH = ROOT / "figures" / "inomeado.svg"
OUTPUT_PATH = ROOT / "data" / "svg_geometries.npz"
GRID_SIZE = 100
SVG_NS = "http://www.w3.org/2000/svg"


def read_svg_elements(svg_path: Path) -> tuple[tuple[float, float, float, float], list[tuple[float, float, float, float]]]:
    """Lê o contorno retangular arredondado e os dois contatos azuis.

    Referência: Eqs. R7 e R9 do DOCS/Report.md.
    """
    root = ET.parse(svg_path).getroot()

    cavity_element = next(
        element for element in root.iter()
        if element.attrib.get("id") == "rect29"
    )

    blue_elements = [
        element for element in root.iter("{" + SVG_NS + "}rect")
        if "fill:#0000ff" in element.attrib.get("style", "")
    ]
    if len(blue_elements) != 2:
        raise RuntimeError(
            f"Esperados exatamente dois contatos azuis em {svg_path.name}; "
            f"encontrados {len(blue_elements)}"
        )

    cavity = (
        float(cavity_element.attrib["x"]),
        float(cavity_element.attrib["y"]),
        float(cavity_element.attrib["x"])
        + float(cavity_element.attrib["width"]),
        float(cavity_element.attrib["y"])
        + float(cavity_element.attrib["height"]),
    )

    terminals = []
    for element in blue_elements:
        x = float(element.attrib["x"])
        y = float(element.attrib["y"])
        terminals.append(
            (x, y, x + float(element.attrib["width"]), y + float(element.attrib["height"]))
        )

    return cavity, terminals


def build_mask(cavity: tuple[float, float, float, float]) -> tuple[np.ndarray, dict[str, tuple[int, int]], tuple[float, float, float, float], float]:
    """Rasteriza o interior da fronteira preta em uma grade 48 por 48.

    Referência: Eq. R7 do DOCS/Report.md.
    """
    x0, y0, x1, y1 = cavity
    center_x = (x0 + x1) / 2.0
    center_y = (y0 + y1) / 2.0
    width = x1 - x0
    height = y1 - y0

    scale = min((GRID_SIZE - 16) / width, (GRID_SIZE - 16) / height)
    offset_x = (GRID_SIZE - width * scale) / 2.0 - x0 * scale
    offset_y = (GRID_SIZE - height * scale) / 2.0 - y0 * scale

    def to_grid(point_x: float, point_y: float) -> tuple[float, float]:
        return point_x * scale + offset_x, point_y * scale + offset_y

    grid_cavity = (*to_grid(x0, y0), *to_grid(x1, y1))
    gx0, gy0, gx1, gy1 = grid_cavity
    radius = 11.309946 * scale

    mask = np.zeros((GRID_SIZE, GRID_SIZE), dtype=bool)
    left_center = gx0 + radius
    right_center = gx1 - radius
    top_center = gy0 + radius
    bottom_center = gy1 - radius

    for row in range(GRID_SIZE):
        y = row + 0.5
        for col in range(GRID_SIZE):
            x = col + 0.5
            if not (gx0 <= x <= gx1 and gy0 <= y <= gy1):
                continue

            outside_top_left = (
                x < left_center
                and y < top_center
                and (x - left_center) ** 2 + (y - top_center) ** 2 > radius ** 2
            )
            outside_top_right = (
                x > right_center
                and y < top_center
                and (x - right_center) ** 2 + (y - top_center) ** 2 > radius ** 2
            )
            outside_bottom_left = (
                x < left_center
                and y > bottom_center
                and (x - left_center) ** 2 + (y - bottom_center) ** 2 > radius ** 2
            )
            outside_bottom_right = (
                x > right_center
                and y > bottom_center
                and (x - right_center) ** 2 + (y - bottom_center) ** 2 > radius ** 2
            )

            if not (
                outside_top_left
                or outside_top_right
                or outside_bottom_left
                or outside_bottom_right
            ):
                mask[row, col] = True

    return mask, {"center": (int(round(center_x)), int(round(center_y)))}, grid_cavity, scale


def choose_horizontal_terminals(mask: np.ndarray, terminals: list[tuple[float, float, float, float]], cavity: tuple[float, float, float, float], scale: float) -> tuple[np.ndarray, np.ndarray]:
    """Projeta os contatos laterais azuis nas bordas esquerda e direita.

    Referência: Eq. R9 do DOCS/Report.md.
    """
    x0, y0, x1, y1 = cavity
    grid_x_offset = (GRID_SIZE - (x1 - x0) * scale) / 2.0 - x0 * scale
    grid_y_offset = (GRID_SIZE - (y1 - y0) * scale) / 2.0 - y0 * scale

    def to_row(svg_y: float) -> int:
        return int(round(svg_y * scale + grid_y_offset))

    left_terminal = min(terminals, key=lambda box: (box[0] + box[2]) / 2.0)
    right_terminal = max(terminals, key=lambda box: (box[0] + box[2]) / 2.0)

    gx0 = int(round(grid_x_offset + x0 * scale))
    gx1 = int(round(grid_x_offset + x1 * scale))

    def lateral_strip(terminal: tuple[float, float, float, float], side: str) -> np.ndarray:
        row_start = max(0, to_row(terminal[1]))
        row_stop = min(GRID_SIZE, to_row(terminal[3]) + 1)

        sites = []
        for row in range(row_start, row_stop):
            occupied = np.where(mask[row, :])[0]
            if len(occupied):
                col = int(occupied.min()) if side == "left" else int(occupied.max())
                if mask[row, col]:
                    sites.append((row, col))

        strip = np.asarray(sites, dtype=np.int64)
        if len(strip) == 0:
            raise RuntimeError("Contato azul lateral não toca a máscara")
        return strip

    left_sites = lateral_strip(left_terminal, "left")
    right_sites = lateral_strip(right_terminal, "right")

    return left_sites, right_sites


def main() -> None:
    """Salva a máscara e os dois contatos em `data/svg_geometries.npz`.

    Referências: Eqs. R7, R9 e R10 do DOCS/Report.md.
    """
    cavity, terminals = read_svg_elements(SVG_PATH)
    mask, _metadata, grid_cavity, scale = build_mask(cavity)
    left_sites, right_sites = choose_horizontal_terminals(mask, terminals, cavity, scale)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    np.savez(
        OUTPUT_PATH,
        mask=mask,
        cavity=np.asarray(cavity, dtype=float),
        grid_cavity=np.asarray(grid_cavity, dtype=float),
        terminals=np.asarray(terminals, dtype=float),
        left_sites=left_sites,
        right_sites=right_sites,
        grid_size=np.asarray(GRID_SIZE, dtype=np.int64),
        source_svg=str(SVG_PATH.relative_to(ROOT)),
    )

    print(f"Máscara salva em {OUTPUT_PATH.relative_to(ROOT)}")
    print(f"Grade: {GRID_SIZE}×{GRID_SIZE}")
    print(f"Sítios internos: {np.count_nonzero(mask)}")
    print(f"Contato lateral esquerdo: {len(left_sites)} sítios")
    print(f"Contato lateral direito: {len(right_sites)} sítios")


if __name__ == "__main__":
    main()
