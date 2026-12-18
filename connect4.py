import math
import random
import time

ROWS, COLS = 6, 7
H = ROWS + 1  # seven bits per column, including one empty bit so lines don't wrap
CENTER_ORDER = [3, 2, 4, 1, 5, 0, 6]


def cell_bit(col, row):
    return 1 << (col * H + row)


# We store the board as two bitboards, one number for each player.
# Each column uses 7 bits: 6 for the cells and 1 empty bit on top,
# so a line of four can't wrap around into the next column.
class Board:
    def __init__(self):
        self.bb = [0, 0]  # one bitboard per player
        self.height = [c * H for c in range(COLS)]  # next free bit in each column
        self.history = []

    @property
    def to_move(self):
        return len(self.history) % 2

    def can_play(self, col):
        return self.height[col] < col * H + ROWS

    def legal_moves(self, ordered=False):
        cols = CENTER_ORDER if ordered else range(COLS)
        return [c for c in cols if self.can_play(c)]

    def play(self, col):
        self.bb[self.to_move] |= 1 << self.height[col]
        self.height[col] += 1
        self.history.append(col)

    def undo(self):
        col = self.history.pop()
        self.height[col] -= 1
        self.bb[self.to_move] ^= 1 << self.height[col]

    # To check for a win, we shift the board in one direction and AND it with itself.
    # If anything is still left after doing this twice, there are four in a row.
    @staticmethod
    def has_four(bb):
        for s in (1, H, H - 1, H + 1):  # vertical, horizontal, two diagonals
            m = bb & (bb >> s)
            if m & (m >> 2 * s):
                return True
        return False

    def last_mover_won(self):
        return len(self.history) > 0 and self.has_four(self.bb[1 - self.to_move])

    def is_full(self):
        return len(self.history) == ROWS * COLS

    def __str__(self):
        lines = []
        for r in reversed(range(ROWS)):
            row = ""
            for c in range(COLS):
                if self.bb[0] & cell_bit(c, r):
                    row += "X "
                elif self.bb[1] & cell_bit(c, r):
                    row += "O "
                else:
                    row += ". "
            lines.append(row)
        lines.append("0 1 2 3 4 5 6")
        return "\n".join(lines)


def board_from_moves(moves):
    b = Board()
    for c in moves:
        b.play(c)
    return b


# all 69 lines of four, stored as bit masks
WINDOWS = []
for c in range(COLS):
    for r in range(ROWS):
        for dc, dr in [(1, 0), (0, 1), (1, 1), (1, -1)]:
            cells = [(c + i * dc, r + i * dr) for i in range(4)]
            if all(0 <= x < COLS and 0 <= y < ROWS for x, y in cells):
                WINDOWS.append(sum(cell_bit(x, y) for x, y in cells))

CENTER_MASK = sum(cell_bit(3, r) for r in range(ROWS))


# Our line-based heuristics look at all 69 lines of four. We give points for lines
# with two or three of our pieces and take away points for the opponent's lines.
def window_score(board, player, opp_three_weight):
    own, opp = board.bb[player], board.bb[1 - player]
    score = 0
    # only count lines where the other player has no pieces
    for w in WINDOWS:
        a = (own & w).bit_count()
        b = (opp & w).bit_count()
        if b == 0:
            score += {2: 2, 3: 5}.get(a, 0)
        elif a == 0:
            score -= {2: 2, 3: opp_three_weight}.get(b, 0)
    return score


def centre_score(board, player):
    own, opp = board.bb[player], board.bb[1 - player]
    return 3 * ((own & CENTER_MASK).bit_count() - (opp & CENTER_MASK).bit_count())


def h0_none(board, player):
    return 0


def h1_centre(board, player):
    return centre_score(board, player)


def h2_windows(board, player):
    return window_score(board, player, 5)


def h2_centre(board, player):
    return window_score(board, player, 5) + centre_score(board, player)


def h2_block(board, player):
    return window_score(board, player, 8)


def h3_combined(board, player):
    return window_score(board, player, 8) + centre_score(board, player)


WIN = 1_000_000


# Minimax: on our turn we take the highest value and on the opponent's turn the lowest.
# When prune is True we also keep alpha and beta and stop early once alpha >= beta,
# and when order is True we try the centre columns first so we can prune more.
def minimax(board, depth, maximizing, root, heuristic, alpha, beta, prune, order, stats):
    stats[0] += 1
    # check for a win before evaluating the board
    if board.last_mover_won():
        # prefer faster wins and slower losses
        return WIN + depth if 1 - board.to_move == root else -(WIN + depth)
    if board.is_full():
        return 0
    if depth == 0:
        return heuristic(board, root)

    best = -math.inf if maximizing else math.inf
    # with ordering on, we try the centre columns first to help with pruning
    for col in board.legal_moves(ordered=order):
        board.play(col)
        v = minimax(board, depth - 1, not maximizing, root, heuristic, alpha, beta, prune, order, stats)
        board.undo()  # restore the board before trying the next move
        if maximizing:
            best = max(best, v)
            alpha = max(alpha, best)
        else:
            best = min(best, v)
            beta = min(beta, best)
        if prune and alpha >= beta:
            break  # searching further cannot change the result
    return best


class RandomAgent:
    def __init__(self, seed=None):
        self.rng = random.Random(seed)

    def choose(self, board):
        return self.rng.choice(board.legal_moves())


class MinimaxAgent:
    def __init__(self, depth=6, heuristic=h2_centre, prune=True, order=True):
        self.depth = depth
        self.heuristic = heuristic
        self.prune = prune
        self.order = order
        self.last_nodes = 0
        self.last_value = None

    def choose(self, board):
        stats = [0]  # node counter
        root = board.to_move
        alpha, best_val, best_col = -math.inf, -math.inf, None
        # try every move and keep the one with the best minimax value
        for col in board.legal_moves(ordered=self.order):
            board.play(col)
            v = minimax(board, self.depth - 1, False, root, self.heuristic,
                        alpha, math.inf, self.prune, self.order, stats)
            board.undo()
            if v > best_val:
                best_val, best_col = v, col
            if self.prune:
                alpha = max(alpha, best_val)
        self.last_nodes, self.last_value = stats[0], best_val
        return best_col


def play_game(agent0, agent1, opening=()):
    # returns 0 or 1 for the winner, None for a draw
    board = board_from_moves(opening)
    agents = [agent0, agent1]
    while True:
        if board.last_mover_won():
            return 1 - board.to_move
        if board.is_full():
            return None
        board.play(agents[board.to_move].choose(board))


def play_vs_human(depth=6, heuristic=h2_centre, human_first=True):
    ai = MinimaxAgent(depth, heuristic)
    board = Board()
    human = 0 if human_first else 1
    print("You are", "X" if human == 0 else "O")
    while not board.last_mover_won() and not board.is_full():
        print(board, "\n")
        if board.to_move == human:
            col = None
            while col not in board.legal_moves():
                try:
                    col = int(input("Your move (0-6): "))
                except ValueError:
                    pass
        else:
            col = ai.choose(board)
            print("AI plays column", col)
        board.play(col)
    print(board)
    if board.last_mover_won():
        print("You win!" if 1 - board.to_move == human else "The AI wins.")
    else:
        print("Draw.")