# Day 23: Chess Game — LLD

## Problem Statement

Design a Chess Game that supports:
- Board setup with all pieces in correct starting positions
- Piece movement validation (each piece has different rules)
- Turn management (White → Black → White...)
- Check detection (is the king under attack?)
- Basic game state tracking (IN_PROGRESS, CHECK, CHECKMATE, STALEMATE)

---

## Step 1 — Requirements Breakdown

**Functional Requirements:**
- Initialize board with standard chess setup
- Move a piece from source to destination
- Validate each move according to piece rules
- Detect if a king is in check after a move
- Track whose turn it is
- Detect checkmate and stalemate

**Constraints:**
- Pieces cannot move to squares occupied by same-color pieces
- A move that puts your own king in check is illegal
- En passant and castling are out of scope (advanced rules)

---

## Step 2 — Entities → Classes

| Noun | Class or Attribute? |
|------|-------------------|
| Game | ✓ Class |
| Board | ✓ Class |
| Square | ✓ Class (position on board) |
| Piece | ✓ Abstract Class |
| King, Queen, Rook, Bishop, Knight, Pawn | ✓ Subclasses |
| Color | Enum (WHITE, BLACK) |
| PieceType | Enum (KING, QUEEN, ROOK, BISHOP, KNIGHT, PAWN) |
| GameStatus | Enum (IN_PROGRESS, CHECK, CHECKMATE, STALEMATE) |
| Move | ✓ Dataclass (from_pos, to_pos, piece, captured) |

---

## Step 3 — Relationships

```
Game
  ├── board: Board
  ├── current_turn: Color
  ├── status: GameStatus
  └── move_history: list[Move]

Board
  └── grid: 8×8 list of (Piece | None)

Piece (abstract)
  ├── color: Color
  └── valid_moves(board, pos) → list[Position]  ← abstract

King / Queen / Rook / Bishop / Knight / Pawn
  └── each implements valid_moves()
```

---

## Step 4 — Core Methods

```
Game:
  move(from_pos, to_pos)           → bool
  get_valid_moves(pos)             → list[Position]
  is_in_check(color)               → bool
  is_checkmate(color)              → bool
  is_stalemate(color)              → bool
  display()                        → None

Board:
  get(row, col)                    → Piece | None
  set(row, col, piece)             → None
  is_valid_pos(row, col)           → bool
  clone()                          → Board (for check simulation)

Piece:
  valid_moves(board, pos)          → list[tuple] ← abstract
  symbol                           → str (property)
```

---

## Step 5 — Design Patterns Used

| Pattern | Where | Why |
|---------|-------|-----|
| **Template Method** | Piece base class | Common move validation wrapper |
| **Strategy** | Each Piece subclass | Each piece IS a movement strategy |
| **Command** | Move dataclass | Record and potentially replay moves |
| **Prototype** | Board.clone() | Simulate moves to check legality |

---

## Complete Implementation

See `solution.py` for the full runnable code.

### Board Representation

```python
# 8x8 grid, row 0 = rank 1 (White's back row), row 7 = rank 8 (Black's back row)
# Columns 0-7 = files a-h

class Board:
    def __init__(self):
        self._grid: list[list[Optional[Piece]]] = [
            [None] * 8 for _ in range(8)
        ]
    
    def get(self, row: int, col: int) -> Optional[Piece]:
        return self._grid[row][col]
    
    def set(self, row: int, col: int, piece: Optional[Piece]) -> None:
        self._grid[row][col] = piece
```

### Move Validation Pattern

Every move goes through this logic:
```
1. Is there a piece of my color at from_pos?
2. Is to_pos a valid destination per the piece's rules?
3. Simulate the move on a cloned board
4. Is my king still safe after the move?  (if not → illegal)
5. Apply the move to the real board
6. Is the opponent's king now in check? → update game status
```

### Piece Movement Examples

```python
class Rook(Piece):
    def valid_moves(self, board, pos):
        moves = []
        row, col = pos
        for dr, dc in [(0,1),(0,-1),(1,0),(-1,0)]:   # 4 directions
            r, c = row + dr, col + dc
            while board.is_valid_pos(r, c):
                target = board.get(r, c)
                if target is None:
                    moves.append((r, c))
                elif target.color != self.color:
                    moves.append((r, c))   # capture
                    break
                else:
                    break   # blocked by same-color
                r, c = r + dr, c + dc
        return moves

class Knight(Piece):
    def valid_moves(self, board, pos):
        row, col = pos
        offsets = [(-2,-1),(-2,1),(-1,-2),(-1,2),
                   (1,-2),(1,2),(2,-1),(2,1)]
        return [(row+dr, col+dc)
                for dr, dc in offsets
                if board.is_valid_pos(row+dr, col+dc)
                and (board.get(row+dr, col+dc) is None
                     or board.get(row+dr, col+dc).color != self.color)]
```

### Check Detection

```python
def is_in_check(self, color: Color) -> bool:
    # Find king's position
    king_pos = self._find_king(color)
    opponent = Color.BLACK if color == Color.WHITE else Color.WHITE
    # See if any opponent piece can move to king's square
    for row in range(8):
        for col in range(8):
            piece = self.board.get(row, col)
            if piece and piece.color == opponent:
                if king_pos in piece.valid_moves(self.board, (row, col)):
                    return True
    return False
```

---

## Board Display

```
  a  b  c  d  e  f  g  h
8 ♜  ♞  ♝  ♛  ♚  ♝  ♞  ♜
7 ♟  ♟  ♟  ♟  ♟  ♟  ♟  ♟
6 .  .  .  .  .  .  .  .
5 .  .  .  .  .  .  .  .
4 .  .  .  .  .  .  .  .
3 .  .  .  .  .  .  .  .
2 ♙  ♙  ♙  ♙  ♙  ♙  ♙  ♙
1 ♖  ♘  ♗  ♕  ♔  ♗  ♘  ♖
```

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase3_LLD/Day23_Chess_Game
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up

**Day 24: Elevator System** — Multiple elevators, floor requests, optimal scheduling, door control, and emergency stops.
