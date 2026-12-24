"""Rregullat e shahut: pozicioni nga FEN, gjenerimi i levizjeve legale dhe notacioni.

Tabela eshte liste me 64 fusha: indeksi 0 = a1, 7 = h1, 63 = h8. Figurat e bardha jane
shkronja te medha (PNBRQK), te zezat te vogla, fusha bosh eshte ".".
"""

from __future__ import annotations

from typing import List, NamedTuple, Optional

FILES = "abcdefgh"
EMPTY = "."


class Move(NamedTuple):
    frm: int
    to: int
    promotion: str = ""
    flag: str = ""  # "ep" = en passant, "castle" = rokada, "double" = ushtari dy fusha

    def uci(self) -> str:
        return square_name(self.frm) + square_name(self.to) + self.promotion


def square_name(square: int) -> str:
    return FILES[square % 8] + str(square // 8 + 1)


def parse_square(name: str) -> int:
    return (int(name[1]) - 1) * 8 + FILES.index(name[0])


def _targets(square: int, steps) -> List[int]:
    r, f = divmod(square, 8)
    return [(r + dr) * 8 + f + df for dr, df in steps if 0 <= r + dr < 8 and 0 <= f + df < 8]


def _ray(square: int, dr: int, df: int) -> List[int]:
    r, f = divmod(square, 8)
    ray = []
    while 0 <= r + dr < 8 and 0 <= f + df < 8:
        r, f = r + dr, f + df
        ray.append(r * 8 + f)
    return ray


KNIGHT_STEPS = [(1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)]
DIAGONAL = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
STRAIGHT = [(1, 0), (-1, 0), (0, 1), (0, -1)]

KNIGHT = [_targets(s, KNIGHT_STEPS) for s in range(64)]
KING = [_targets(s, DIAGONAL + STRAIGHT) for s in range(64)]
DIAGONAL_RAYS = [[r for r in (_ray(s, *d) for d in DIAGONAL) if r] for s in range(64)]
STRAIGHT_RAYS = [[r for r in (_ray(s, *d) for d in STRAIGHT) if r] for s in range(64)]
QUEEN_RAYS = [DIAGONAL_RAYS[s] + STRAIGHT_RAYS[s] for s in range(64)]
# fushat qe sulmon nje ushtar i bardhe (True) ose i zi (False) nga fusha s
PAWN_ATTACKS = {
    True: [_targets(s, [(1, -1), (1, 1)]) for s in range(64)],
    False: [_targets(s, [(-1, -1), (-1, 1)]) for s in range(64)],
}
# te drejtat e rokades qe humbin kur preket nje fushe
CASTLING_LOST = {0: "Q", 4: "KQ", 7: "K", 56: "q", 60: "kq", 63: "k"}


class Board:
    def __init__(self, fen: str):
        parts = fen.split()
        if len(parts) < 4:
            raise ValueError(f"FEN i paplote: {fen}")

        self.squares = [EMPTY] * 64
        rows = parts[0].split("/")
        if len(rows) != 8:
            raise ValueError("FEN duhet te kete 8 rreshta")
        for i, row in enumerate(rows):
            file = 0
            for ch in row:
                if ch.isdigit():
                    file += int(ch)
                else:
                    if ch not in "PNBRQKpnbrqk" or file > 7:
                        raise ValueError(f"rresht i gabuar ne FEN: {row}")
                    self.squares[(7 - i) * 8 + file] = ch
                    file += 1
            if file != 8:
                raise ValueError(f"rresht i gabuar ne FEN: {row}")

        self.white = parts[1] == "w"
        self.castling = "" if parts[2] == "-" else parts[2]
        self.ep = None if parts[3] == "-" else parse_square(parts[3])
        if self.squares.count("K") != 1 or self.squares.count("k") != 1:
            raise ValueError("duhet saktesisht nga nje mbret per secilen ngjyre")
        self.kings = {True: self.squares.index("K"), False: self.squares.index("k")}
        self._history = []

    # ------------------------------------------------------------------ sulmet

    def attacked(self, square: int, by_white: bool) -> bool:
        """A sulmohet fusha nga ngjyra by_white."""
        b = self.squares
        pawn, knight, bishop, rook, queen, king = "PNBRQK" if by_white else "pnbrqk"
        for s in PAWN_ATTACKS[not by_white][square]:
            if b[s] == pawn:
                return True
        for s in KNIGHT[square]:
            if b[s] == knight:
                return True
        for s in KING[square]:
            if b[s] == king:
                return True
        for rays, sliders in ((DIAGONAL_RAYS, (bishop, queen)), (STRAIGHT_RAYS, (rook, queen))):
            for ray in rays[square]:
                for s in ray:
                    if b[s] != EMPTY:
                        if b[s] in sliders:
                            return True
                        break
        return False

    def in_check(self) -> bool:
        return self.attacked(self.kings[self.white], not self.white)

    # ------------------------------------------------------------ gjenerimi

    def pseudo_moves(self) -> List[Move]:
        """Levizjet sipas levizjes se figurave, pa kontrolluar nese mbreti mbetet ne shah."""
        b = self.squares
        white = self.white
        moves: List[Move] = []
        for frm in range(64):
            piece = b[frm]
            if piece == EMPTY or piece.isupper() != white:
                continue
            kind = piece.upper()
            if kind == "P":
                self._pawn_moves(frm, moves)
            elif kind in "NK":
                for to in (KNIGHT if kind == "N" else KING)[frm]:
                    if b[to] == EMPTY or b[to].isupper() != white:
                        moves.append(Move(frm, to))
                if kind == "K":
                    self._castle_moves(moves)
            else:
                rays = QUEEN_RAYS if kind == "Q" else DIAGONAL_RAYS if kind == "B" else STRAIGHT_RAYS
                for ray in rays[frm]:
                    for to in ray:
                        if b[to] == EMPTY:
                            moves.append(Move(frm, to))
                            continue
                        if b[to].isupper() != white:
                            moves.append(Move(frm, to))
                        break
        return moves

    def _pawn_moves(self, frm: int, moves: List[Move]) -> None:
        b = self.squares
        white = self.white
        step = 8 if white else -8
        start_rank, last_rank = (1, 7) if white else (6, 0)

        def add(to: int, flag: str = "") -> None:
            if to // 8 == last_rank:
                moves.extend(Move(frm, to, p, flag) for p in "qrbn")
            else:
                moves.append(Move(frm, to, "", flag))

        one = frm + step
        if b[one] == EMPTY:
            add(one)
            if frm // 8 == start_rank and b[one + step] == EMPTY:
                add(one + step, "double")
        for to in PAWN_ATTACKS[white][frm]:
            if b[to] != EMPTY and b[to].isupper() != white:
                add(to)
            elif to == self.ep:
                add(to, "ep")

    def _castle_moves(self, moves: List[Move]) -> None:
        b = self.squares
        white = self.white
        home = 4 if white else 60
        rook = "R" if white else "r"
        sides = (("K" if white else "k", 3, (1, 2), (1, 2)), ("Q" if white else "q", -4, (-1, -2, -3), (-1, -2)))
        for right, rook_offset, empty, safe in sides:
            if (right in self.castling and self.kings[white] == home and b[home + rook_offset] == rook
                    and all(b[home + o] == EMPTY for o in empty)
                    and not self.attacked(home, not white)
                    and all(not self.attacked(home + o, not white) for o in safe)):
                moves.append(Move(home, home + safe[-1], "", "castle"))

    def legal_moves(self) -> List[Move]:
        legal = []
        for move in self.pseudo_moves():
            if self._is_legal(move):
                legal.append(move)
        return legal

    def has_legal_move(self) -> bool:
        return any(self._is_legal(m) for m in self.pseudo_moves())

    def _is_legal(self, move: Move) -> bool:
        mover = self.white
        self.push(move)
        ok = not self.attacked(self.kings[mover], not mover)
        self.pop()
        return ok

    # ------------------------------------------------------------ levizja

    def push(self, move: Move) -> None:
        b = self.squares
        frm, to, promotion, flag = move
        piece = b[frm]
        captured_square = to
        if flag == "ep":
            captured_square = to - 8 if self.white else to + 8
        captured = b[captured_square]
        self._history.append((move, piece, captured, captured_square, self.castling, self.ep))

        b[captured_square] = EMPTY
        b[frm] = EMPTY
        b[to] = piece if not promotion else (promotion.upper() if self.white else promotion)
        if flag == "castle":
            rook_from, rook_to = (frm + 3, frm + 1) if to > frm else (frm - 4, frm - 1)
            b[rook_to], b[rook_from] = b[rook_from], EMPTY
        if piece in "Kk":
            self.kings[self.white] = to
        for square in (frm, to):
            for right in CASTLING_LOST.get(square, ""):
                self.castling = self.castling.replace(right, "")
        self.ep = (frm + to) // 2 if flag == "double" else None
        self.white = not self.white

    def pop(self) -> None:
        move, piece, captured, captured_square, self.castling, self.ep = self._history.pop()
        self.white = not self.white
        b = self.squares
        b[move.to] = EMPTY
        b[captured_square] = captured
        b[move.frm] = piece
        if move.flag == "castle":
            rook_from, rook_to = (move.frm + 3, move.frm + 1) if move.to > move.frm else (move.frm - 4, move.frm - 1)
            b[rook_from], b[rook_to] = b[rook_to], EMPTY
        if piece in "Kk":
            self.kings[self.white] = move.frm

    # ------------------------------------------------------------ shfaqja

    def san(self, move: Move) -> str:
        """Notacioni standard algjebrik (p.sh. Qxd5, Kg7, e8=Q+)."""
        piece = self.squares[move.frm].upper()
        capture = self.squares[move.to] != EMPTY or move.flag == "ep"
        if move.flag == "castle":
            text = "O-O" if move.to > move.frm else "O-O-O"
        elif piece == "P":
            text = (FILES[move.frm % 8] + "x" if capture else "") + square_name(move.to)
            if move.promotion:
                text += "=" + move.promotion.upper()
        else:
            others = [m.frm for m in self.legal_moves()
                      if m.to == move.to and m.frm != move.frm and self.squares[m.frm].upper() == piece]
            origin = ""
            if others:
                if all(o % 8 != move.frm % 8 for o in others):
                    origin = FILES[move.frm % 8]
                elif all(o // 8 != move.frm // 8 for o in others):
                    origin = str(move.frm // 8 + 1)
                else:
                    origin = square_name(move.frm)
            text = piece + origin + ("x" if capture else "") + square_name(move.to)
        self.push(move)
        if self.in_check():
            text += "+" if self.has_legal_move() else "#"
        self.pop()
        return text

    def variation(self, moves: List[Move]) -> str:
        """Vargu i levizjeve ne notacion me numra, duke filluar nga pozicioni aktual."""
        parts = []
        number = 1
        for i, move in enumerate(moves):
            if self.white:
                parts.append(f"{number}.")
            elif i == 0:
                parts.append(f"{number}...")
            parts.append(self.san(move))
            if not self.white:
                number += 1
            self.push(move)
        for _ in moves:
            self.pop()
        return " ".join(parts)

    def __str__(self) -> str:
        border = "  +" + "---+" * 8
        lines = [border]
        for r in range(7, -1, -1):
            cells = " | ".join(p if p != EMPTY else " " for p in self.squares[r * 8:r * 8 + 8])
            lines.append(f"{r + 1} | {cells} |")
            lines.append(border)
        lines.append("    " + "   ".join(FILES))
        return "\n".join(lines)
