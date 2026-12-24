"""MiniMax dhe Alpha-Beta Pruning.

E bardha eshte MAX, e zeza eshte MIN. Te dy algoritmet perdorin te njejtin vleresim, te
njejten renditje levizjesh dhe e zevendesojne levizjen me te mire vetem kur gjejne nje
STRIKT me te mire. Prandaj japin saktesisht te njejten levizje, vlere dhe PV.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import List, Tuple

from chess_engine import EMPTY, Board, Move
from evaluation import MATERIAL, evaluate

INFINITY = 10 ** 9
MATE = 100_000  # mat ne ply gjysme-levizje vlen MATE - ply


@dataclass
class Result:
    best_move: Move
    score: int
    pv: List[Move]
    nodes: int
    seconds: float
    cutoffs: int


class Searcher:
    def __init__(self, board: Board, pruning: bool, ordering: bool = False):
        self.board = board
        self.pruning = pruning
        self.ordering = ordering
        self.nodes = 0
        self.cutoffs = 0

    def moves(self) -> List[Move]:
        moves = self.board.legal_moves()
        if self.ordering:
            moves.sort(key=self._priority, reverse=True)
        return moves

    def _priority(self, move: Move) -> int:
        """MVV-LVA: se pari marrjet e figurave te medha me figura te vogla."""
        b = self.board.squares
        score = MATERIAL[move.promotion.upper()] if move.promotion else 0
        if b[move.to] != EMPTY:
            score += 10 * MATERIAL[b[move.to].upper()] - MATERIAL[b[move.frm].upper()] // 10 + 1000
        elif move.flag == "ep":
            score += 10 * MATERIAL["P"] + 1000
        return score

    def terminal_score(self, ply: int) -> int:
        """Pozicion pa levizje legale: mat ose pat."""
        if not self.board.in_check():
            return 0
        return -(MATE - ply) if self.board.white else MATE - ply

    def leaf(self, ply: int) -> int:
        if not self.board.has_legal_move():
            return self.terminal_score(ply)
        return evaluate(self.board)

    def search(self, depth: int, ply: int, alpha: int, beta: int) -> Tuple[int, List[Move]]:
        self.nodes += 1
        if depth == 0:
            return self.leaf(ply), []
        moves = self.moves()
        if not moves:
            return self.terminal_score(ply), []

        maximizing = self.board.white
        best = -INFINITY if maximizing else INFINITY
        line: List[Move] = []
        for move in moves:
            self.board.push(move)
            score, rest = self.search(depth - 1, ply + 1, alpha, beta)
            self.board.pop()

            if (score > best) if maximizing else (score < best):
                best, line = score, [move] + rest
            if not self.pruning:
                continue
            if maximizing:
                alpha = max(alpha, best)
            else:
                beta = min(beta, best)
            if alpha >= beta:
                self.cutoffs += 1
                break
        return best, line


def run(board: Board, depth: int, pruning: bool, ordering: bool = False) -> Result:
    if depth < 1:
        raise ValueError("thellesia duhet te jete se paku 1")
    searcher = Searcher(board, pruning, ordering)
    start = time.perf_counter()
    score, line = searcher.search(depth, 0, -INFINITY, INFINITY)
    seconds = time.perf_counter() - start
    if not line:
        raise ValueError("pozicioni nuk ka levizje legale (mat ose pat)")
    return Result(line[0], score, line, searcher.nodes, seconds, searcher.cutoffs)


def format_score(score: int) -> str:
    if abs(score) > MATE - 1000:
        moves = (MATE - abs(score) + 1) // 2
        return f"{'+' if score > 0 else '-'}M{moves}"
    return f"{score / 100:+.2f}"
