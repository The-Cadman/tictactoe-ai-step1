"""
Tic-Tac-Toe با عامل هوشمند (گام اول پروژه آزمایشگاه هوش مصنوعی)

بهبودها نسبت به کد کلاسی:
  1. جداسازی منطق بازی (Board) از نمایش و ورودی/خروجی
  2. تشخیص برنده (ردیف، ستون، دو قطر) و مساوی
  3. اعتبارسنجی ورودی و حرکت‌های نامعتبر
  4. حریف تصادفی و حریف هوشمند Minimax (با هرس آلفا-بتا)
  5. تابع ارزیابی (نرخ برد/مساوی/باخت) مطابق notes/risks.md
"""

import random

EMPTY, X, O = 0, 1, 2
SYMBOLS = {EMPTY: ".", X: "X", O: "O"}

WIN_LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),   # ردیف‌ها
    (0, 3, 6), (1, 4, 7), (2, 5, 8),   # ستون‌ها
    (0, 4, 8), (2, 4, 6),              # قطرها
]


class Board:
    """صفحه ۳×۳ بازی دوز؛ خانه‌ها با اندیس ۰ تا ۸ شماره‌گذاری می‌شوند."""

    def __init__(self):
        self.cells = [EMPTY] * 9
        self.turn = X  # بازیکن X همیشه شروع می‌کند

    def copy(self):
        b = Board()
        b.cells = self.cells[:]
        b.turn = self.turn
        return b

    def legal_moves(self):
        return [i for i, c in enumerate(self.cells) if c == EMPTY]

    def play(self, move):
        """انجام حرکت؛ در صورت نامعتبر بودن ValueError می‌دهد."""
        if not isinstance(move, int) or not 0 <= move <= 8:
            raise ValueError("حرکت باید عددی بین ۰ تا ۸ باشد.")
        if self.cells[move] != EMPTY:
            raise ValueError("این خانه قبلاً پر شده است.")
        if self.winner() is not None:
            raise ValueError("بازی تمام شده است.")
        self.cells[move] = self.turn
        self.turn = O if self.turn == X else X

    def winner(self):
        """برنده (X یا O) را برمی‌گرداند؛ در صورت نبودن برنده None."""
        for a, b, c in WIN_LINES:
            if self.cells[a] != EMPTY and self.cells[a] == self.cells[b] == self.cells[c]:
                return self.cells[a]
        return None

    def is_draw(self):
        return self.winner() is None and not self.legal_moves()

    def is_over(self):
        return self.winner() is not None or not self.legal_moves()

    def __str__(self):
        rows = []
        for r in range(3):
            rows.append(" ".join(SYMBOLS[self.cells[3 * r + c]] for c in range(3)))
        return "\n".join(rows)


# ---------------------------- عامل‌ها ----------------------------

class RandomAgent:
    """حریف تصادفی: یکی از خانه‌های خالی را به‌صورت تصادفی انتخاب می‌کند."""

    def __init__(self, rng=None):
        self.rng = rng or random.Random()

    def choose(self, board):
        return self.rng.choice(board.legal_moves())


class MinimaxAgent:
    """حریف بهینه: Minimax با هرس آلفا-بتا. هرگز در دوز نمی‌بازد."""

    def choose(self, board):
        me = board.turn
        best_score, best_move = -2, None
        for move in board.legal_moves():
            nxt = board.copy()
            nxt.play(move)
            score = self._minimax(nxt, me, -2, 2)
            if score > best_score:
                best_score, best_move = score, move
        return best_move

    def _minimax(self, board, me, alpha, beta):
        w = board.winner()
        if w is not None:
            return 1 if w == me else -1
        if board.is_draw():
            return 0
        maximizing = board.turn == me
        best = -2 if maximizing else 2
        for move in board.legal_moves():
            nxt = board.copy()
            nxt.play(move)
            score = self._minimax(nxt, me, alpha, beta)
            if maximizing:
                best = max(best, score)
                alpha = max(alpha, best)
            else:
                best = min(best, score)
                beta = min(beta, best)
            if alpha >= beta:
                break
        return best


class HumanAgent:
    """بازیکن انسانی با اعتبارسنجی ورودی."""

    def choose(self, board):
        while True:
            raw = input("خانه (۰ تا ۸): ").strip()
            try:
                move = int(raw)
                if move not in board.legal_moves():
                    raise ValueError
                return move
            except ValueError:
                print("ورودی نامعتبر است؛ یک خانه خالی بین ۰ تا ۸ وارد کنید.")


# ---------------------------- اجرای بازی ----------------------------

def play_game(agent_x, agent_o, verbose=False):
    """یک بازی کامل؛ برنده (X/O) یا None برای مساوی را برمی‌گرداند."""
    board = Board()
    agents = {X: agent_x, O: agent_o}
    while not board.is_over():
        move = agents[board.turn].choose(board)
        board.play(move)
        if verbose:
            print(board, "\n")
    return board.winner()


def evaluate(agent, opponent, n_games=1000, seed=42):
    """
    ارزیابی عامل در برابر حریف: نیمی از بازی‌ها با شروع عامل و نیمی با شروع حریف.
    خروجی: دیکشنری برد/مساوی/باخت.
    """
    random.seed(seed)
    result = {"win": 0, "draw": 0, "loss": 0}
    for i in range(n_games):
        agent_is_x = i % 2 == 0
        if agent_is_x:
            w = play_game(agent, opponent)
            mine = X
        else:
            w = play_game(opponent, agent)
            mine = O
        if w is None:
            result["draw"] += 1
        elif w == mine:
            result["win"] += 1
        else:
            result["loss"] += 1
    return result


def print_result(title, result, n):
    print(f"{title}: برد {100*result['win']/n:.1f}٪ | "
          f"مساوی {100*result['draw']/n:.1f}٪ | "
          f"باخت {100*result['loss']/n:.1f}٪")


if __name__ == "__main__":
    N = 1000
    rng = random.Random(42)
    smart = MinimaxAgent()

    print_result("Minimax در برابر تصادفی", evaluate(smart, RandomAgent(rng), N), N)
    print_result("Minimax در برابر Minimax", evaluate(smart, MinimaxAgent(), 100), 100)

    print("\nحالا شما در برابر Minimax بازی کنید (شما X هستید):\n")
    play_game(HumanAgent(), smart, verbose=True)
