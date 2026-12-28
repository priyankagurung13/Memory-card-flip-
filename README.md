# Memory Card AI Game

A memory card matching game where a human player competes against an AI opponent. The board contains 20 cards arranged in a 5 × 4 grid, representing 10 matching pairs.

The AI is a model-based, goal-based agent. It stores revealed card positions and symbols in its internal memory and uses simple heuristic rules to choose its next move. It cannot see hidden cards, so it must make decisions using only the information revealed during the game.

## Features

- Human player vs AI opponent
- 20 cards and 10 matching pairs
- Three difficulty levels:
  - Easy: AI remembers 40% of revealed cards
  - Medium: AI remembers 70% of revealed cards
  - Hard: AI remembers 100% of revealed cards
- AI heuristic decision-making
- Score tracking for both players
- Restart option
- Colourful card design with three card-back styles

## How the AI Works

When a card is revealed, the AI may store its position and symbol in `ai_memory`, depending on the selected difficulty level.

During its turn, the AI:

1. Checks whether it remembers both cards of a matching pair.
2. If a known pair exists, it flips those cards.
3. Otherwise, it flips an unknown card.
4. If it remembers the matching card, it flips that card.
5. Otherwise, it flips another unknown card.

This creates an imperfect-memory opponent instead of an AI that can inspect hidden cards.

## Technologies Used

- Python for AI memory, decisions, game rules and the local server
- HTML for page structure and forms
- CSS for design and layout

## Project Files

```text
game.py     - AI logic, game rules and local server
index.html  - Page structure
style.css   - Page and card design
```

## How to Run

Run the Python file:

```bash
python game.py
```

Then open this address in your browser:

```text
http://localhost:8000
```
