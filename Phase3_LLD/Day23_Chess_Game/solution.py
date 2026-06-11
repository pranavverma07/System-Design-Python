"""
Day 23: Chess Game — Complete Solution
=======================================
Patterns used: Template Method (Piece), Strategy (each piece = movement strategy),
               Command (Move), Prototype (Board.clone for check simulation)
Run this file directly to see the demo.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from copy import deepcopy
from dataclasses import dataclass
from enum import Enum, auto
from typing import Optional


# =============================================================================
# Enums
# =============================================================================

class Color(Enum):
    WHITE = "White"
    BLACK = "Black"

    def opponent(self) -> "Color":
        return Color.BLACK if self == Color.WHITE else Color.WHITE


class PieceType(Enum):
    KING   = "King"
    QUEEN  = "Queen"
    ROOK   = "Rook"
    BISHOP = "Bishop"
    KNIGHT = "Knight"
    PAWN   = "Pawn"


class GameStatus(Enum):
    IN_PROGRESS = auto()
    CHECK       = auto()
    CHECKMATE   = auto()
    STALEMATE   = auto()
    DRAW        = auto()


# =============================================================================
# Position helper
# =============================================================================

Position = tuple[int, int]   # (row, col), row 0 = rank 1


def pos_to_notation(pos: Position) -> str:
    row, col = pos
    return f"{chr(ord('a') + col)}{row + 1}"


def notation_to_pos(notation: str) -> Position:
    col = ord(notation[0].lower()) - ord('a')
    row = int(notation[1]) - 1
    return (row, col)


# =============================================================================
# Move Record
# =============================================================================

@dataclass
class Move:
    from_pos: Position
    to_pos:   Position
    piece:    "Piece"
    captured: Optional["Piece"] = None

    def __repr__(self):
        cap = f" ×{self.captured.piece_type.value}" if self.captured else ""
        return (f"{self.piece.color.value[0]}{self.piece.symbol} "
                f"{pos_to_notation(self.from_pos)}→{pos_to_notation(self.to_pos)}{cap}")


# =============================================================================
# Piece Hierarchy
# =============================================================================

class Piece(ABC):
    def __init__(self, color: Color):
        self._color = color

    @property
    def color(self) -> Color:
        return self._color

    @property
    @abstractmethod
    def piece_type(self) -> PieceType:
        pass

    @property
    @abstractmethod
    def symbol(self) -> str:
        """Unicode chess symbol."""
        pass

    @abstractmethod
    def candidate_moves(self, board: "Board", pos: Position) -> list[Position]:
        """Raw squares this piece can reach (ignoring check)."""
        pass

    def valid_moves(self, board: "Board", pos: Position) -> list[Position]:
        return self.candidate_moves(board, pos)

    def _is_capturable(self, board: "Board", row: int, col: int) -> bool:
        target = board.get(row, col)
        return target is not None and target.color != self._color

    def _is_empty_or_capturable(self, board: "Board", row: int, col: int) -> bool:
        target = board.get(row, col)
        return target is None or target.color != self._color

    def __repr__(self):
        return f"{self._color.value[0]}{self.piece_type.value}"


class King(Piece):
    @property
    def piece_type(self) -> PieceType:
        return PieceType.KING

    @property
    def symbol(self) -> str:
        return "♔" if self._color == Color.WHITE else "♚"

    def candidate_moves(self, board: "Board", pos: Position) -> list[Position]:
        row, col = pos
        moves = []
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                r, c = row + dr, col + dc
                if board.is_valid_pos(r, c) and self._is_empty_or_capturable(board, r, c):
                    moves.append((r, c))
        return moves


class Queen(Piece):
    @property
    def piece_type(self) -> PieceType:
        return PieceType.QUEEN

    @property
    def symbol(self) -> str:
        return "♕" if self._color == Color.WHITE else "♛"

    def candidate_moves(self, board: "Board", pos: Position) -> list[Position]:
        return _sliding_moves(self, board, pos,
                              [(0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)])


class Rook(Piece):
    @property
    def piece_type(self) -> PieceType:
        return PieceType.ROOK

    @property
    def symbol(self) -> str:
        return "♖" if self._color == Color.WHITE else "♜"

    def candidate_moves(self, board: "Board", pos: Position) -> list[Position]:
        return _sliding_moves(self, board, pos, [(0,1),(0,-1),(1,0),(-1,0)])


class Bishop(Piece):
    @property
    def piece_type(self) -> PieceType:
        return PieceType.BISHOP

    @property
    def symbol(self) -> str:
        return "♗" if self._color == Color.WHITE else "♝"

    def candidate_moves(self, board: "Board", pos: Position) -> list[Position]:
        return _sliding_moves(self, board, pos, [(1,1),(1,-1),(-1,1),(-1,-1)])


class Knight(Piece):
    @property
    def piece_type(self) -> PieceType:
        return PieceType.KNIGHT

    @property
    def symbol(self) -> str:
        return "♘" if self._color == Color.WHITE else "♞"

    def candidate_moves(self, board: "Board", pos: Position) -> list[Position]:
        row, col = pos
        offsets = [(-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)]
        return [(row+dr, col+dc)
                for dr, dc in offsets
                if board.is_valid_pos(row+dr, col+dc)
                and self._is_empty_or_capturable(board, row+dr, col+dc)]


class Pawn(Piece):
    @property
    def piece_type(self) -> PieceType:
        return PieceType.PAWN

    @property
    def symbol(self) -> str:
        return "♙" if self._color == Color.WHITE else "♟"

    def candidate_moves(self, board: "Board", pos: Position) -> list[Position]:
        row, col = pos
        moves    = []
        direction = 1 if self._color == Color.WHITE else -1
        start_row = 1 if self._color == Color.WHITE else 6

        # Forward one square
        r = row + direction
        if board.is_valid_pos(r, col) and board.get(r, col) is None:
            moves.append((r, col))
            # Forward two squares from start
            if row == start_row:
                r2 = row + 2 * direction
                if board.is_valid_pos(r2, col) and board.get(r2, col) is None:
                    moves.append((r2, col))

        # Diagonal captures
        for dc in (-1, 1):
            r, c = row + direction, col + dc
            if board.is_valid_pos(r, c) and self._is_capturable(board, r, c):
                moves.append((r, c))

        return moves


# Shared sliding piece logic
def _sliding_moves(piece: Piece, board: "Board", pos: Position,
                   directions: list[tuple]) -> list[Position]:
    row, col = pos
    moves    = []
    for dr, dc in directions:
        r, c = row + dr, col + dc
        while board.is_valid_pos(r, c):
            target = board.get(r, c)
            if target is None:
                moves.append((r, c))
            elif target.color != piece.color:
                moves.append((r, c))   # capture and stop
                break
            else:
                break                  # blocked by same color
            r, c = r + dr, c + dc
    return moves


# =============================================================================
# Board
# =============================================================================

class Board:
    def __init__(self):
        self._grid: list[list[Optional[Piece]]] = [[None] * 8 for _ in range(8)]

    def get(self, row: int, col: int) -> Optional[Piece]:
        return self._grid[row][col]

    def set(self, row: int, col: int, piece: Optional[Piece]) -> None:
        self._grid[row][col] = piece

    def is_valid_pos(self, row: int, col: int) -> bool:
        return 0 <= row < 8 and 0 <= col < 8

    def clone(self) -> "Board":
        return deepcopy(self)

    def find_king(self, color: Color) -> Optional[Position]:
        for row in range(8):
            for col in range(8):
                piece = self._grid[row][col]
                if piece and piece.color == color and piece.piece_type == PieceType.KING:
                    return (row, col)
        return None

    def all_pieces(self, color: Color) -> list[tuple[Position, Piece]]:
        result = []
        for row in range(8):
            for col in range(8):
                piece = self._grid[row][col]
                if piece and piece.color == color:
                    result.append(((row, col), piece))
        return result

    def display(self) -> None:
        print("  " + "  ".join(chr(ord('a') + c) for c in range(8)))
        for row in range(7, -1, -1):
            rank = str(row + 1)
            cells = []
            for col in range(8):
                piece = self._grid[row][col]
                cells.append(piece.symbol if piece else "·")
            print(f"{rank} " + "  ".join(cells))
        print()

    @classmethod
    def setup(cls) -> "Board":
        board = cls()
        back_row = [Rook, Knight, Bishop, Queen, King, Bishop, Knight, Rook]

        for col, PClass in enumerate(back_row):
            board.set(0, col, PClass(Color.WHITE))   # White back row (rank 1)
            board.set(7, col, PClass(Color.BLACK))   # Black back row (rank 8)

        for col in range(8):
            board.set(1, col, Pawn(Color.WHITE))     # White pawns (rank 2)
            board.set(6, col, Pawn(Color.BLACK))     # Black pawns (rank 7)

        return board


# =============================================================================
# Game
# =============================================================================

class Game:
    def __init__(self):
        self._board       = Board.setup()
        self._turn        = Color.WHITE
        self._status      = GameStatus.IN_PROGRESS
        self._history:    list[Move] = []

    @property
    def status(self) -> GameStatus:
        return self._status

    @property
    def current_turn(self) -> Color:
        return self._turn

    @property
    def board(self) -> Board:
        return self._board

    # ── Public API ──────────────────────────────────────────────────────────
    def move(self, from_notation: str, to_notation: str) -> bool:
        if self._status in (GameStatus.CHECKMATE, GameStatus.STALEMATE):
            print(f"Game over: {self._status.name}")
            return False

        from_pos = notation_to_pos(from_notation)
        to_pos   = notation_to_pos(to_notation)
        piece    = self._board.get(*from_pos)

        if piece is None:
            print(f"No piece at {from_notation}")
            return False

        if piece.color != self._turn:
            print(f"It is {self._turn.value}'s turn")
            return False

        legal = self.get_legal_moves(from_pos)
        if to_pos not in legal:
            print(f"Illegal move: {from_notation}→{to_notation}")
            return False

        # Apply move
        captured = self._board.get(*to_pos)
        self._apply_move(from_pos, to_pos)

        move_record = Move(from_pos, to_pos, piece, captured)
        self._history.append(move_record)

        print(f"  {move_record}")

        # Update turn and status
        self._turn = self._turn.opponent()
        self._update_status()
        return True

    def get_legal_moves(self, pos: Position) -> list[Position]:
        piece = self._board.get(*pos)
        if not piece:
            return []
        candidates = piece.candidate_moves(self._board, pos)
        legal = []
        for to_pos in candidates:
            if not self._would_leave_king_in_check(pos, to_pos, piece.color):
                legal.append(to_pos)
        return legal

    def is_in_check(self, color: Color) -> bool:
        king_pos = self._board.find_king(color)
        if king_pos is None:
            return False
        opponent = color.opponent()
        for pos, piece in self._board.all_pieces(opponent):
            if king_pos in piece.candidate_moves(self._board, pos):
                return True
        return False

    def display(self) -> None:
        status_str = self._status.name
        if self._status == GameStatus.CHECK:
            status_str += f" ({self._turn.value}'s king is in check)"
        print(f"\nTurn: {self._turn.value}   Status: {status_str}")
        self._board.display()

    # ── Helpers ─────────────────────────────────────────────────────────────
    def _apply_move(self, from_pos: Position, to_pos: Position) -> None:
        piece = self._board.get(*from_pos)
        self._board.set(*to_pos, piece)
        self._board.set(*from_pos, None)

    def _would_leave_king_in_check(self, from_pos: Position,
                                    to_pos: Position, color: Color) -> bool:
        sim = self._board.clone()
        piece = sim.get(*from_pos)
        sim.set(*to_pos, piece)
        sim.set(*from_pos, None)
        # Check if king is under attack on simulated board
        king_pos = sim.find_king(color)
        if king_pos is None:
            return True
        opponent = color.opponent()
        for row in range(8):
            for col in range(8):
                p = sim.get(row, col)
                if p and p.color == opponent:
                    if king_pos in p.candidate_moves(sim, (row, col)):
                        return True
        return False

    def _has_any_legal_move(self, color: Color) -> bool:
        for pos, piece in self._board.all_pieces(color):
            if self.get_legal_moves(pos):
                return True
        return False

    def _update_status(self) -> None:
        color = self._turn   # whose turn it now is
        in_check   = self.is_in_check(color)
        has_moves  = self._has_any_legal_move(color)

        if in_check and not has_moves:
            self._status = GameStatus.CHECKMATE
            winner = color.opponent()
            print(f"\nCHECKMATE! {winner.value} wins!")
        elif not in_check and not has_moves:
            self._status = GameStatus.STALEMATE
            print("\nSTALEMATE! Draw.")
        elif in_check:
            self._status = GameStatus.CHECK
        else:
            self._status = GameStatus.IN_PROGRESS


# =============================================================================
# Demo
# =============================================================================

if __name__ == "__main__":
    print("=" * 50)
    print("  CHESS GAME DEMO")
    print("=" * 50)

    game = Game()
    game.display()

    print("--- Scholar's Mate attempt (4-move checkmate) ---")
    moves = [
        ("e2", "e4"),   # White pawn
        ("e7", "e5"),   # Black pawn
        ("d1", "h5"),   # White queen
        ("b8", "c6"),   # Black knight
        ("f1", "c4"),   # White bishop
        ("a7", "a6"),   # Black pawn (wrong defense)
        ("h5", "f7"),   # White queen — checkmate!
    ]

    for w, b in zip(moves[::2], moves[1::2]):
        ok = game.move(*w)
        if not ok:
            break
        game.display()
        if game.status in (GameStatus.CHECKMATE, GameStatus.STALEMATE):
            break
        ok = game.move(*b)
        if not ok:
            break
        game.display()
        if game.status in (GameStatus.CHECKMATE, GameStatus.STALEMATE):
            break

    if game.status not in (GameStatus.CHECKMATE, GameStatus.STALEMATE):
        game.move(*moves[-1])
        game.display()

    print(f"\nFinal status: {game.status.name}")
    print(f"\nMove history:")
    for i, move in enumerate(game._history, 1):
        print(f"  {i}. {move}")

    # ── Edge case: illegal move ─────────────────────────────────────────────
    print("\n--- New game: illegal move tests ---")
    game2 = Game()
    game2.move("e2", "e5")   # pawn can't jump 3 squares
    game2.move("b1", "b3")   # knight doesn't move like that
    game2.move("e2", "e4")   # legal pawn move
    print(f"Status: {game2.status.name}")
