"""Funksioni i vleresimit. Rezultati eshte ne centipawn (100 = nje ushtar), nga kendi i
te bardhit: pozitiv = e bardha me mire, negativ = e zeza me mire.

    vleresimi = materiali + pozicioni i figurave + siguria e mbretit + avantazhi pozicional
"""

from __future__ import annotations

from typing import Dict

from chess_engine import EMPTY, KING, KNIGHT, PAWN_ATTACKS, DIAGONAL_RAYS, STRAIGHT_RAYS, QUEEN_RAYS, Board

MATERIAL = {"P": 100, "N": 320, "B": 330, "R": 500, "Q": 900, "K": 0}
PHASE_WEIGHT = {"N": 1, "B": 1, "R": 2, "Q": 4}  # 24 = hapja, 0 = fundloje pa figura


def _table(rows: str):
    """Tabela shkruhet si shihet nga e bardha (rreshti 8 lart); kthehet me indeksin 0 = a1."""
    values = [[int(v) for v in row.split()] for row in rows.strip().splitlines()]
    return [v for row in reversed(values) for v in row]


PIECE_SQUARE = {
    "P": _table("""
          0   0   0   0   0   0   0   0
         50  50  50  50  50  50  50  50
         10  10  20  30  30  20  10  10
          5   5  10  25  25  10   5   5
          0   0   0  20  20   0   0   0
          5  -5 -10   0   0 -10  -5   5
          5  10  10 -20 -20  10  10   5
          0   0   0   0   0   0   0   0"""),
    "N": _table("""
        -50 -40 -30 -30 -30 -30 -40 -50
        -40 -20   0   0   0   0 -20 -40
        -30   0  10  15  15  10   0 -30
        -30   5  15  20  20  15   5 -30
        -30   0  15  20  20  15   0 -30
        -30   5  10  15  15  10   5 -30
        -40 -20   0   5   5   0 -20 -40
        -50 -40 -30 -30 -30 -30 -40 -50"""),
    "B": _table("""
        -20 -10 -10 -10 -10 -10 -10 -20
        -10   0   0   0   0   0   0 -10
        -10   0   5  10  10   5   0 -10
        -10   5   5  10  10   5   5 -10
        -10   0  10  10  10  10   0 -10
        -10  10  10  10  10  10  10 -10
        -10   5   0   0   0   0   5 -10
        -20 -10 -10 -10 -10 -10 -10 -20"""),
    "R": _table("""
          0   0   0   0   0   0   0   0
          5  10  10  10  10  10  10   5
         -5   0   0   0   0   0   0  -5
         -5   0   0   0   0   0   0  -5
         -5   0   0   0   0   0   0  -5
         -5   0   0   0   0   0   0  -5
         -5   0   0   0   0   0   0  -5
          0   0   0   5   5   0   0   0"""),
    "Q": _table("""
        -20 -10 -10  -5  -5 -10 -10 -20
        -10   0   0   0   0   0   0 -10
        -10   0   5   5   5   5   0 -10
         -5   0   5   5   5   5   0  -5
          0   0   5   5   5   5   0  -5
        -10   5   5   5   5   5   0 -10
        -10   0   5   0   0   0   0 -10
        -20 -10 -10  -5  -5 -10 -10 -20"""),
}

# mbreti: ne mesloje qendron i fshehur, ne fundloje shkon ne qender
KING_MIDGAME = _table("""
    -30 -40 -40 -50 -50 -40 -40 -30
    -30 -40 -40 -50 -50 -40 -40 -30
    -30 -40 -40 -50 -50 -40 -40 -30
    -30 -40 -40 -50 -50 -40 -40 -30
    -20 -30 -30 -40 -40 -30 -30 -20
    -10 -20 -20 -20 -20 -20 -20 -10
     20  20   0   0   0   0  20  20
     20  30  10   0   0  10  30  20""")
KING_ENDGAME = _table("""
    -50 -40 -30 -20 -20 -30 -40 -50
    -30 -20 -10   0   0 -10 -20 -30
    -30 -10  20  30  30  20 -10 -30
    -30 -10  30  40  40  30 -10 -30
    -30 -10  30  40  40  30 -10 -30
    -30 -10  20  30  30  20 -10 -30
    -30 -30   0   0   0   0 -30 -30
    -50 -30 -30 -30 -30 -30 -30 -50""")

MOBILITY = {"N": 4, "B": 4, "R": 2, "Q": 1}
SHIELD_BONUS = 10          # per cdo ushtar para mbretit
RING_ATTACK_PENALTY = 8    # per cdo fushe prane mbretit qe sulmohet
CHECK_PENALTY = 20
PASSED_BONUS = [0, 10, 20, 30, 50, 80, 120, 0]  # sipas rreshtit te arritur
DOUBLED_PENALTY = 15
ISOLATED_PENALTY = 15
BISHOP_PAIR_BONUS = 30


def breakdown(board: Board) -> Dict[str, int]:
    """Vleresimi i ndare ne kater elementet e detyres (e bardha minus e zeza)."""
    b = board.squares
    material = squares = safety = positional = 0
    phase = min(24, sum(PHASE_WEIGHT.get(p.upper(), 0) for p in b if p != EMPTY))
    pawns = {True: [], False: []}
    for s, p in enumerate(b):
        if p in "Pp":
            pawns[p == "P"].append(s)
    bishops = {True: 0, False: 0}

    for s, piece in enumerate(b):
        if piece == EMPTY:
            continue
        white = piece.isupper()
        sign = 1 if white else -1
        kind = piece.upper()
        relative = s if white else s ^ 56  # pasqyrim vertikal per te zezen
        material += sign * MATERIAL[kind]

        if kind == "K":
            squares += sign * ((KING_MIDGAME[relative] * phase + KING_ENDGAME[relative] * (24 - phase)) // 24)
            safety += sign * _king_safety(board, s, white, phase)
            continue
        squares += sign * PIECE_SQUARE[kind][relative]

        if kind == "B":
            bishops[white] += 1
        if kind in MOBILITY:
            positional += sign * MOBILITY[kind] * _mobility(b, s, kind, white)
        elif kind == "P":
            positional += sign * _pawn_structure(s, white, pawns)

    for white, count in bishops.items():
        if count >= 2:
            positional += BISHOP_PAIR_BONUS if white else -BISHOP_PAIR_BONUS

    return {"material": material, "pozicioni i figurave": squares,
            "siguria e mbretit": safety, "avantazhi pozicional": positional}


def evaluate(board: Board) -> int:
    return sum(breakdown(board).values())


def _mobility(b, square: int, kind: str, white: bool) -> int:
    if kind == "N":
        return sum(1 for s in KNIGHT[square] if b[s] == EMPTY or b[s].isupper() != white)
    rays = QUEEN_RAYS if kind == "Q" else DIAGONAL_RAYS if kind == "B" else STRAIGHT_RAYS
    count = 0
    for ray in rays[square]:
        for s in ray:
            if b[s] == EMPTY:
                count += 1
                continue
            if b[s].isupper() != white:
                count += 1
            break
    return count


def _king_safety(board: Board, king: int, white: bool, phase: int) -> int:
    b = board.squares
    pawn = "P" if white else "p"
    forward = 1 if white else -1
    score = 0
    rank, file = divmod(king, 8)
    for f in (file - 1, file, file + 1):
        r = rank + forward
        if 0 <= f < 8 and 0 <= r < 8 and b[r * 8 + f] == pawn:
            score += SHIELD_BONUS
    # sulmet rreth mbretit kane peshe vetem kur kundershtari ka ende mbreteresha
    if ("q" if white else "Q") in b:
        score -= RING_ATTACK_PENALTY * sum(1 for s in KING[king] if board.attacked(s, not white))
        if board.attacked(king, not white):
            score -= CHECK_PENALTY
    return score


def _pawn_structure(square: int, white: bool, pawns) -> int:
    rank, file = divmod(square, 8)
    own, other = pawns[white], pawns[not white]
    score = 0
    if sum(1 for s in own if s % 8 == file) > 1:
        score -= DOUBLED_PENALTY
    if not any(abs(s % 8 - file) == 1 for s in own):
        score -= ISOLATED_PENALTY
    ahead = (lambda r: r > rank) if white else (lambda r: r < rank)
    if not any(abs(s % 8 - file) <= 1 and ahead(s // 8) for s in other):
        score += PASSED_BONUS[rank if white else 7 - rank]
    if any(square in PAWN_ATTACKS[white][s] for s in own):
        score += 10  # ushtar i mbrojtur nga ushtar
    return score
