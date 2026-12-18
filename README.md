# Connect Four AI (CS152 final project)

A Connect Four AI that uses minimax search with alpha-beta pruning.

Play it in the browser: https://ganaabuauf7.github.io/connect4-ai/

## How to run

- Browser: open the link above and click a column.
- Desktop: `python play_gui.py` (Python 3.10 or newer).
- Notebook: open `Connect4_AI.ipynb` and run all cells (needs `matplotlib` and `ipywidgets`).

## Files

- `connect4.py`: board, heuristics and minimax search
- `play_gui.py`: a simple window to play against the AI
- `index.html`: the browser version (runs the same Python code with Pyodide)
- `Connect4_AI.ipynb`: tests, experiments and results

## Results

![results](figures/results.png)

- At depth 6, alpha-beta with centre-first ordering searched about 96% fewer positions than plain minimax.
- The best heuristic counts open lines of four and adds a small bonus for the centre column.
- The final agent searches 6 moves ahead.

Made with help from Claude (Anthropic).
