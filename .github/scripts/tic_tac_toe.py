"""Playable Neon Tic-Tac-Toe vs Tactical AI engine for GitHub Profile README."""

from __future__ import annotations

import json
import os
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STATE_PATH = Path(__file__).resolve().parent / "game_state.json"
README_PATH = ROOT / "README.md"

REPO_SLUG = os.environ.get("GITHUB_REPOSITORY", "Fishy-Arko/Fishy-Arko")
COORDS = ["A1", "B1", "C1", "A2", "B2", "C2", "A3", "B3", "C3"]
WIN_LINES = [
    (0, 1, 2),
    (3, 4, 5),
    (6, 7, 8),
    (0, 3, 6),
    (1, 4, 7),
    (2, 5, 8),
    (0, 4, 8),
    (2, 4, 6),
]


def load_state() -> dict:
    with STATE_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_state(state: dict) -> None:
    with STATE_PATH.open("w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
        f.write("\n")


def check_winner(board: list[str]) -> str | None:
    for a, b, c in WIN_LINES:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    if all(cell != "" for cell in board):
        return "DRAW"
    return None


def minimax(board: list[str], maximizing: bool) -> int:
    winner = check_winner(board)
    if winner == "O":
        return 10
    if winner == "X":
        return -10
    if winner == "DRAW":
        return 0

    best = -100 if maximizing else 100
    token = "O" if maximizing else "X"
    for idx in range(9):
        if board[idx] == "":
            board[idx] = token
            score = minimax(board, not maximizing)
            board[idx] = ""
            best = max(best, score) if maximizing else min(best, score)
    return best


def choose_ai_move(board: list[str]) -> int:
    empty = [i for i, cell in enumerate(board) if cell == ""]
    if not empty:
        return -1

    # Always take immediate win or block immediate threat
    for token in ("O", "X"):
        for idx in empty:
            board[idx] = token
            if check_winner(board) == token:
                board[idx] = ""
                return idx
            board[idx] = ""

    # 80% optimal Minimax, 20% playful tactical choice so challengers can win sometimes
    if random.random() < 0.20 and len(empty) > 2:
        return random.choice(empty)

    best_score = -100
    best_moves: list[int] = []
    for idx in empty:
        board[idx] = "O"
        score = minimax(board, False)
        board[idx] = ""
        if score > best_score:
            best_score = score
            best_moves = [idx]
        elif score == best_score:
            best_moves.append(idx)
    return random.choice(best_moves)


def render_board_markdown(state: dict) -> str:
    board = state["board"]
    scores = state["scores"]
    status = state["status"]
    winner = state["winner"]
    last_player = state["last_player"]
    last_move = state["last_move"]

    if status == "finished":
        if winner == "X":
            banner = f"🏆 **Challengers Win!** (`@{last_player}` landed the winning `X`) — Click **New Game** to play again!"
        elif winner == "O":
            banner = "🤖 **Cyber-AI (`O`) Wins!** — Click **New Game** for a rematch!"
        else:
            banner = "⚡ **Stalemate Draw!** — Click **New Game** to break the tie!"
    else:
        banner = f"🎮 **Your Turn (`X`)** · Last action: `{last_move}` (`@{last_player}`)"

    rows = []
    for r in range(3):
        cells = []
        for c in range(3):
            idx = r * 3 + c
            val = board[idx]
            coord = COORDS[idx]
            if val == "X":
                cells.append(f'<td align="center"><img src="./assets/game/x.svg" alt="X at {coord}" width="76" /></td>')
            elif val == "O":
                cells.append(f'<td align="center"><img src="./assets/game/o.svg" alt="O at {coord}" width="76" /></td>')
            elif status == "active":
                issue_url = (
                    f"https://github.com/{REPO_SLUG}/issues/new"
                    f"?title=ttt%3Amove%3A{idx}"
                    f"&body=Just+click+%22Submit+new+issue%22+to+place+your+X+at+{coord}."
                )
                cells.append(
                    f'<td align="center"><a href="{issue_url}">'
                    f'<img src="./assets/game/cell-{idx}.svg" alt="Play X at {coord}" width="76" />'
                    f"</a></td>"
                )
            else:
                cells.append(
                    f'<td align="center"><img src="./assets/game/cell-{idx}.svg" alt="Empty {coord}" width="76" /></td>'
                )
        rows.append("    <tr>\n      " + "\n      ".join(cells) + "\n    </tr>")

    reset_url = (
        f"https://github.com/{REPO_SLUG}/issues/new"
        "?title=ttt%3Areset"
        "&body=Just+click+%22Submit+new+issue%22+to+start+a+fresh+Tic-Tac-Toe+match."
    )

    return "\n".join(
        [
            '<div align="center">',
            f"  <p>{banner}</p>",
            "  <table>",
            *rows,
            "  </table>",
            "  <p>",
            f"    <code>Challengers (X): {scores['player']}</code> &nbsp;·&nbsp;",
            f"    <code>Draws: {scores['draws']}</code> &nbsp;·&nbsp;",
            f"    <code>Cyber-AI (O): {scores['ai']}</code>",
            "  </p>",
            "  <p>",
            f'    <a href="{reset_url}">',
            '      <img src="https://img.shields.io/badge/New%20Game%20%2F%20Reset-0F172A?style=for-the-badge&logo=githubactions&logoColor=00F5D4" alt="Start a New Tic-Tac-Toe Game" />',
            "    </a>",
            "  </p>",
            "</div>",
        ]
    )


def update_readme(state: dict) -> None:
    content = README_PATH.read_text(encoding="utf-8")
    block = f"<!-- TTT-START -->\n{render_board_markdown(state)}\n<!-- TTT-END -->"
    updated, count = re.subn(
        r"<!-- TTT-START -->.*?<!-- TTT-END -->",
        block,
        content,
        flags=re.DOTALL,
    )
    if count != 1:
        raise RuntimeError("Could not locate unique TTT-START / TTT-END markers in README.md")
    README_PATH.write_text(updated, encoding="utf-8")


def process_command(command: str, actor: str) -> str:
    state = load_state()
    cmd = command.strip().lower()

    if cmd == "ttt:reset":
        state["board"] = [""] * 9
        state["status"] = "active"
        state["winner"] = None
        state["last_player"] = actor
        state["last_move"] = "Board reset"
        save_state(state)
        update_readme(state)
        return f"🔄 Board reset by @{actor}! A fresh Cyber-Grid Tic-Tac-Toe match is ready."

    match = re.fullmatch(r"ttt:move:([0-8])", cmd)
    if not match:
        return "⚠️ Unrecognized command. Use `ttt:move:<0-8>` or `ttt:reset`."

    pos = int(match.group(1))
    if state["status"] != "active":
        return "🎮 This match has already ended! Click **New Game / Reset** on the profile README to start a fresh round."

    if state["board"][pos] != "":
        return f"⚠️ Tile `{COORDS[pos]}` is already occupied! Please pick another open tile on the profile README."

    state["board"][pos] = "X"
    state["last_player"] = actor
    state["last_move"] = f"X → {COORDS[pos]}"

    outcome = check_winner(state["board"])
    if outcome == "X":
        state["status"] = "finished"
        state["winner"] = "X"
        state["scores"]["player"] += 1
        save_state(state)
        update_readme(state)
        return f"🏆 Nice move, @{actor}! You placed `X` at `{COORDS[pos]}` and won the match!"

    if outcome == "DRAW":
        state["status"] = "finished"
        state["winner"] = "DRAW"
        state["scores"]["draws"] += 1
        save_state(state)
        update_readme(state)
        return f"⚡ @{actor} placed `X` at `{COORDS[pos]}` — match ended in a Draw!"

    ai_pos = choose_ai_move(state["board"])
    state["board"][ai_pos] = "O"
    state["last_move"] = f"X → {COORDS[pos]}, AI O → {COORDS[ai_pos]}"

    ai_outcome = check_winner(state["board"])
    if ai_outcome == "O":
        state["status"] = "finished"
        state["winner"] = "O"
        state["scores"]["ai"] += 1
        reply = f"🤖 @{actor} played `X` at `{COORDS[pos]}`, and Cyber-AI countered with `O` at `{COORDS[ai_pos]}` to win!"
    elif ai_outcome == "DRAW":
        state["status"] = "finished"
        state["winner"] = "DRAW"
        state["scores"]["draws"] += 1
        reply = f"⚡ @{actor} played `X` at `{COORDS[pos]}`, Cyber-AI played `O` at `{COORDS[ai_pos]}` — Draw!"
    else:
        reply = f"✅ @{actor} played `X` at `{COORDS[pos]}` · Cyber-AI countered with `O` at `{COORDS[ai_pos]}`. Your turn!"

    save_state(state)
    update_readme(state)
    return reply


def main() -> int:
    command = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("ISSUE_TITLE", "")
    actor = sys.argv[2] if len(sys.argv) > 2 else os.environ.get("ISSUE_ACTOR", "challenger")
    if not command:
        print("Usage: tic_tac_toe.py <command> <actor>")
        return 1
    reply = process_command(command, actor)
    print(reply)
    summary_file = os.environ.get("REPLY_OUT")
    if summary_file:
        Path(summary_file).write_text(reply, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
