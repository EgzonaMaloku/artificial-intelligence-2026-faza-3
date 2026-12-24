"""MiniMax dhe Alpha-Beta Pruning ne fundlojen e detyres.

    python main.py                     te dy skenaret, thellesite 1-4, shkruan results.md dhe grafiket
    python main.py --max-depth 5       thellesi me e madhe (MiniMax zgjat disa minuta)
    python main.py --fen "..." --depth 4    analizon nje pozicion tjeter
"""

from __future__ import annotations

import argparse
import platform
import statistics
import sys
from pathlib import Path

import charts
from chess_engine import Board
from evaluation import breakdown
from search import format_score, run

HERE = Path(__file__).resolve().parent
START = "8/5pk1/6p1/3q4/3P4/5Q2/5PK1/8 w - - 0 1"
SCENARIOS = [("White to Move", "w"), ("Black to Move", "b")]


def with_side(fen: str, side: str) -> str:
    parts = fen.split()
    parts[1] = side
    return " ".join(parts)


def measure(fen: str, depth: int, pruning: bool, ordering: bool = False):
    """Ekzekuton kerkimin; kerkimet e shkurtra perseriten 5 here dhe merret koha mesatare (mediana)."""
    result = run(Board(fen), depth, pruning, ordering)
    if result.seconds < 1:
        times = [result.seconds] + [run(Board(fen), depth, pruning, ordering).seconds for _ in range(4)]
        result.seconds = statistics.median(times)
    return result


def analyse(fen: str, max_depth: int):
    rows = []
    for depth in range(1, max_depth + 1):
        row = {"depth": depth,
               "mm": measure(fen, depth, pruning=False),
               "ab": measure(fen, depth, pruning=True),
               "ord": measure(fen, depth, pruning=True, ordering=True)}
        mm, ab = row["mm"], row["ab"]
        if (mm.best_move, mm.score, mm.pv) != (ab.best_move, ab.score, ab.pv):
            raise AssertionError(f"MiniMax dhe Alpha-Beta nuk perputhen ne thellesine {depth}")
        print(f"  thellesia {depth}: MiniMax {mm.nodes:>9,} nyje {mm.seconds:8.3f} s | "
              f"Alpha-Beta {ab.nodes:>7,} nyje {ab.seconds:7.3f} s")
        rows.append(row)
    return rows


def report(name: str, fen: str, rows) -> str:
    board = Board(fen)
    out = [f"## {name}", "", f"FEN: `{fen}`", "",
           "| Search Depth | Algorithm | Nodes Explored | Execution Time (ms) | Best Move | Evaluation Score | Principal Variation |",
           "|---|---|---|---|---|---|---|"]
    for row in rows:
        for key, label in (("mm", "MiniMax"), ("ab", "Alpha-Beta")):
            r = row[key]
            out.append(f"| {row['depth']} | {label} | {r.nodes:,} | {r.seconds * 1000:,.1f} | {board.san(r.best_move)} "
                       f"| {format_score(r.score)} | {board.variation(r.pv)} |")
    out += ["", "**Përmirësimi nga Alpha-Beta**", "",
            "| Thellësia | Nyje MiniMax | Nyje Alpha-Beta | Nyje të kursyera | Përshpejtimi (koha) | Degë të prera |",
            "|---|---|---|---|---|---|"]
    for row in rows:
        mm, ab = row["mm"], row["ab"]
        out.append(f"| {row['depth']} | {mm.nodes:,} | {ab.nodes:,} | {100 * (1 - ab.nodes / mm.nodes):.1f}% "
                   f"| {mm.seconds / ab.seconds:.1f}x | {ab.cutoffs:,} |")
    out += ["", "**Shtesë: Alpha-Beta me renditje të lëvizjeve (MVV-LVA, marrjet të parat)**", "",
            "| Thellësia | Nyje | Koha (ms) | Nyje të kursyera ndaj MiniMax | Best Move | Score |",
            "|---|---|---|---|---|---|"]
    for row in rows:
        r = row["ord"]
        out.append(f"| {row['depth']} | {r.nodes:,} | {r.seconds * 1000:,.1f} | {100 * (1 - r.nodes / row['mm'].nodes):.1f}% "
                   f"| {board.san(r.best_move)} | {format_score(r.score)} |")
    return "\n".join(out) + "\n"


def draw(side: str, name: str, rows) -> None:
    depths = [row["depth"] for row in rows]
    for metric, title, ylabel, value in (
            ("nodes", "Nyjet e eksploruara", "nyje", lambda r: r.nodes),
            ("time", "Koha e ekzekutimit", "ms", lambda r: r.seconds * 1000)):
        series = [("MiniMax", "#c0392b", [value(r["mm"]) for r in rows]),
                  ("Alpha-Beta", "#2980b9", [value(r["ab"]) for r in rows]),
                  ("Alpha-Beta + renditje", "#27ae60", [value(r["ord"]) for r in rows])]
        charts.chart_svg(f"{title} - {name}", ylabel, depths, series, HERE / "grafiket" / f"{metric}_{side}.svg")


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="MiniMax / Alpha-Beta ne shah")
    parser.add_argument("--max-depth", type=int, default=4)
    parser.add_argument("--fen", help="analizon vetem kete pozicion (bashke me --depth)")
    parser.add_argument("--depth", type=int, default=4)
    args = parser.parse_args()

    if args.fen:
        board = Board(args.fen)
        print(board)
        result = run(board, args.depth, pruning=True, ordering=True)
        print(f"Best move: {board.san(result.best_move)}  vleresimi: {format_score(result.score)}")
        print(f"PV: {board.variation(result.pv)}")
        print(f"Nyje: {result.nodes:,}  koha: {result.seconds * 1000:,.1f} ms")
        return

    board = Board(START)
    print(board)
    parts = breakdown(board)
    total = sum(parts.values())
    print(f"Vleresimi statik: {format_score(total)}  " + ", ".join(f"{k} {v / 100:+.2f}" for k, v in parts.items()))

    (HERE / "grafiket").mkdir(exist_ok=True)
    charts.board_svg(board, HERE / "grafiket" / "pozicioni.svg")

    doc = ["# Rezultatet e ekzekutimit", "",
           f"Python {platform.python_version()}, {platform.system()} {platform.release()}. "
           "Vlerësimi është nga këndi i të bardhit (+ e bardha më mirë).", "",
           "## Pozicioni fillestar", "", "```", str(board), "```", "",
           "| Elementi i vlerësimit (statik) | Vlera |", "|---|---|"]
    doc += [f"| {k} | {v / 100:+.2f} |" for k, v in parts.items()] + [f"| **gjithsej** | **{format_score(total)}** |", ""]

    for name, side in SCENARIOS:
        fen = with_side(START, side)
        print(f"\n{name}")
        rows = analyse(fen, args.max_depth)
        best = rows[-1]["ab"]
        side_board = Board(fen)
        print(f"  Best move: {side_board.san(best.best_move)}  vleresimi: {format_score(best.score)}  "
              f"PV: {side_board.variation(best.pv)}")
        draw(side, name, rows)
        doc.append(report(name, fen, rows))

    (HERE / "results.md").write_text("\n".join(doc), encoding="utf-8")
    print("\nU shkruan results.md dhe grafiket/")


if __name__ == "__main__":
    main()
