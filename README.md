# Wordle Advanced (PySide6)

A desktop Wordle-style word guessing game built with **Python + PySide6**. The game shows animated tiles, supports keyboard input, includes a hint popup, and allows restarting after win/lose.

---

## Features

- **Word guessing UI**: 6 rows × 5 tiles (Wordle-like)
- **Keyboard input**: type letters, use **Backspace** to delete, **Enter** to submit
- **Animated tile flip** and row “shake” for invalid guesses
- **Hint popup** (one-time per game)
- **Win/Lose popups** with automatic restart
- **Custom word lists** via `words.txt`

---

## Tech Stack

- Python
- PySide6 (Qt for Python)

---

## Requirements

1. Install Python 3.x
2. Install dependencies:

```bash
pip install -r requirements.txt
```

> Note: `requirements.txt` currently includes PySide6-related packages required to run the GUI.

---

## Run the Game

```bash
python main.py
```

The app will load word candidates from:

- `words.txt`

---

## How to Play

1. A random 5-letter answer is selected from `words.txt`.
2. Enter a 5-letter guess using your keyboard (or the on-screen keyboard).
3. Press **Enter** to submit.
4. Tile colors indicate:
   - 🟩 Green: correct letter in the correct position
   - 🟨 Yellow: letter exists but in the wrong position
   - ⬛ Dark: letter not in the word
5. You have **6 attempts**.
6. Use **💡 Hint** to get a random letter (not in its correct position). The hint is disabled after use.
7. Use **🔄 Restart** to start a new game.

---

## Project Structure

- `main.py` — Main application (UI, game logic, animations)
- `words.txt` — List of candidate words (one per line)
- `requirements.txt` — Python dependencies

---

## Notes / Limitations

- The game expects words in `words.txt` to be **lowercase 5-letter words** (the app converts to lowercase and uses fixed-length checks).

---

## License

(Add license information here if applicable.)

