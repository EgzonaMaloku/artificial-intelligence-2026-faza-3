"""Grafiket dhe tabela e shahut si SVG, pa biblioteka shtese."""

import math

from chess_engine import EMPTY, FILES, Board

GLYPHS = {"K": "♔", "Q": "♕", "R": "♖", "B": "♗", "N": "♘", "P": "♙",
          "k": "♚", "q": "♛", "r": "♜", "b": "♝", "n": "♞", "p": "♟"}


def board_svg(board: Board, path) -> None:
    size = 56
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{size * 8 + 40}" height="{size * 8 + 40}" font-family="sans-serif">',
           '<rect width="100%" height="100%" fill="white"/>']
    for r in range(8):
        for f in range(8):
            x, y = 30 + f * size, 10 + (7 - r) * size
            out.append(f'<rect x="{x}" y="{y}" width="{size}" height="{size}" fill="{"#f0d9b5" if (r + f) % 2 else "#b58863"}"/>')
            piece = board.squares[r * 8 + f]
            if piece != EMPTY:
                out.append(f'<text x="{x + size / 2}" y="{y + size * 0.78}" font-size="{size * 0.8}" text-anchor="middle">{GLYPHS[piece]}</text>')
        out.append(f'<text x="15" y="{15 + (7 - r) * size + size / 2}" text-anchor="middle">{r + 1}</text>')
    for f in range(8):
        out.append(f'<text x="{30 + f * size + size / 2}" y="{30 + 8 * size}" text-anchor="middle">{FILES[f]}</text>')
    out.append("</svg>")
    path.write_text("\n".join(out), encoding="utf-8")


def chart_svg(title: str, ylabel: str, depths, series, path) -> None:
    """Grafik me shtylla me shkalle logaritmike. series = [(emri, ngjyra, vlerat)]."""
    width, height, left, top, bottom = 720, 420, 80, 70, 50
    plot_w, plot_h = width - left - 20, height - top - bottom
    positive = [v for _, _, values in series for v in values]
    low = math.floor(math.log10(min(positive)))
    high = math.ceil(math.log10(max(positive)))

    def y(value):
        return top + plot_h - (math.log10(value) - low) / (high - low) * plot_h

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" font-family="sans-serif" font-size="12">',
           '<rect width="100%" height="100%" fill="white"/>',
           f'<text x="{width / 2}" y="24" font-size="16" text-anchor="middle">{title}</text>',
           f'<text x="18" y="{top + plot_h / 2}" text-anchor="middle" transform="rotate(-90 18 {top + plot_h / 2})">{ylabel} (shkallë logaritmike)</text>']
    for e in range(low, high + 1):
        gy = y(10 ** e)
        out.append(f'<line x1="{left}" y1="{gy}" x2="{width - 20}" y2="{gy}" stroke="#ddd"/>')
        out.append(f'<text x="{left - 8}" y="{gy + 4}" text-anchor="end">{10 ** e:g}</text>')
    group = plot_w / len(depths)
    bar = group * 0.7 / len(series)
    for i, depth in enumerate(depths):
        for j, (_, color, values) in enumerate(series):
            x = left + i * group + group * 0.15 + j * bar
            top_y = y(values[i])
            label = f"{values[i]:,.0f}" if values[i] >= 10 else f"{values[i]:.1f}"
            out.append(f'<rect x="{x}" y="{top_y}" width="{bar - 2}" height="{top + plot_h - top_y}" fill="{color}"/>')
            out.append(f'<text x="{x + bar / 2 - 1}" y="{top_y - 4}" text-anchor="middle" font-size="10">{label}</text>')
        out.append(f'<text x="{left + i * group + group / 2}" y="{height - 30}" text-anchor="middle">thellësia {depth}</text>')
    for j, (name, color, _) in enumerate(series):
        x = left + j * 190
        out.append(f'<rect x="{x}" y="38" width="12" height="12" fill="{color}"/><text x="{x + 18}" y="48">{name}</text>')
    out.append("</svg>")
    path.write_text("\n".join(out), encoding="utf-8")
