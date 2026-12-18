import tkinter as tk

from connect4 import COLS, ROWS, Board, MinimaxAgent, cell_bit

CELL, PAD = 76, 8
COLOURS = {0: "#d62728", 1: "#f2c80f", None: "#ffffff"}
BOARD_BLUE = "#1f4e9c"


class ConnectFourApp:
    def __init__(self, root):
        self.root = root
        root.title("Connect Four vs Minimax AI")
        root.resizable(False, False)

        top = tk.Frame(root, padx=10, pady=8)
        top.pack(fill="x")
        tk.Label(top, text="AI depth:").pack(side="left")
        self.depth = tk.IntVar(value=6)
        tk.Spinbox(top, from_=1, to=7, width=3, textvariable=self.depth).pack(side="left", padx=(2, 12))
        self.ai_first = tk.BooleanVar(value=False)
        tk.Checkbutton(top, text="AI moves first", variable=self.ai_first).pack(side="left")
        tk.Button(top, text="New game", command=self.new_game).pack(side="right")

        w, h = COLS * CELL + 2 * PAD, ROWS * CELL + 2 * PAD
        self.canvas = tk.Canvas(root, width=w, height=h, bg=BOARD_BLUE, highlightthickness=0)
        self.canvas.pack(padx=10)
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<Motion>", self.on_hover)

        self.status = tk.Label(root, font=("Helvetica", 13, "bold"), pady=8)
        self.status.pack()
        self.hover_col = None
        self.new_game()

    def new_game(self):
        self.board = Board()
        self.human = 1 if self.ai_first.get() else 0
        self.thinking = False
        if self.human == 1:
            self.set_status("AI is thinking...")
            self.root.after(50, self.ai_move)
        else:
            self.set_status("Your turn: click a column (you are red).")
        self.draw()

    def on_click(self, event):
        col = (event.x - PAD) // CELL
        if self.thinking or self.game_over() or self.board.to_move != self.human:
            return
        if not (0 <= col < COLS) or not self.board.can_play(col):
            return
        self.board.play(col)
        self.draw()
        if not self.finish_if_over():
            self.thinking = True
            self.set_status("AI is thinking...")
            self.root.after(50, self.ai_move)

    def ai_move(self):
        agent = MinimaxAgent(depth=int(self.depth.get()))
        col = agent.choose(self.board)
        self.board.play(col)
        self.thinking = False
        self.draw()
        if not self.finish_if_over():
            self.set_status(f"AI played column {col} ({agent.last_nodes:,} positions searched). Your turn.")

    def game_over(self):
        return self.board.last_mover_won() or self.board.is_full()

    def finish_if_over(self):
        if self.board.last_mover_won():
            winner = 1 - self.board.to_move
            self.set_status("You win!" if winner == self.human else "The AI wins.")
            return True
        if self.board.is_full():
            self.set_status("Draw.")
            return True
        return False

    def set_status(self, text):
        self.status.config(text=text)

    def on_hover(self, event):
        col = (event.x - PAD) // CELL
        col = col if 0 <= col < COLS else None
        if col != self.hover_col:
            self.hover_col = col
            self.draw()

    def draw(self):
        c = self.canvas
        c.delete("all")
        if self.hover_col is not None and not self.game_over():
            x0 = PAD + self.hover_col * CELL
            c.create_rectangle(x0, 0, x0 + CELL, ROWS * CELL + 2 * PAD, fill="#2b62bf", width=0)
        for col in range(COLS):
            for row in range(ROWS):
                bit = cell_bit(col, row)
                owner = next((p for p in (0, 1) if self.board.bb[p] & bit), None)
                x0 = PAD + col * CELL + 6
                y0 = PAD + (ROWS - 1 - row) * CELL + 6
                c.create_oval(x0, y0, x0 + CELL - 12, y0 + CELL - 12,
                              fill=COLOURS[owner], outline="#163a75", width=2)


def main():
    root = tk.Tk()
    ConnectFourApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
