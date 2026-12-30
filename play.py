import json
import os
import re

STATE_FILE = "game_state.json"
README_FILE = "README.md"

def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            return json.load(f)
    return {"board": [" "] * 9, "turn": "X", "winner": None, "last_player": "Nobody yet"}

def check_winner(b):
    wins = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]
    for x, y, z in wins:
        if b[x] == b[y] == b[z] and b[x] != " ":
            return b[x]
    return "Draw" if " " not in b else None

def render_board(state, repo):
    cells = []
    for i, val in enumerate(state["board"]):
        if val == "X":
            cells.append("❌")
        elif val == "O":
            cells.append("⭕")
        elif state["winner"] is None:
            url = f"https://github.com/{repo}/issues/new?title=move:{i}&body=Just+click+Submit+new+issue+to+play!"
            cells.append(f"[⬜]({url})")
        else:
            cells.append("⬜")

    if state["winner"] == "Draw":
        status = "🤝 **It's a Draw!**"
    elif state["winner"]:
        status = f"🏆 **{state['winner']} wins!** (Final move by @{state['last_player']})"
    else:
        status = f"Next turn: **{state['turn']}** | Last move by @{state['last_player']}"

    reset_url = f"https://github.com/{repo}/issues/new?title=reset&body=Click+Submit+new+issue+to+start+over!"

    return (
        "<!-- TTT_START -->\n"
        "### 🎮 Community Tic-Tac-Toe\n"
        "Click any empty square to make the next move!\n\n"
        f"| {cells[0]} | {cells[1]} | {cells[2]} |\n"
        "| :---: | :---: | :---: |\n"
        f"| {cells[3]} | {cells[4]} | {cells[5]} |\n"
        f"| {cells[6]} | {cells[7]} | {cells[8]} |\n\n"
        f"{status} • [🔄 Start New Game]({reset_url})\n"
        "<!-- TTT_END -->"
    )

def main():
    title = os.environ.get("ISSUE_TITLE", "").strip().lower()
    user = os.environ.get("ISSUE_USER", "someone")
    repo = os.environ.get("REPO", "")
    state = load_state()

    if title == "reset":
        state = {"board": [" "] * 9, "turn": "X", "winner": None, "last_player": user}
    elif title.startswith("move:") and state["winner"] is None:
        try:
            idx = int(title.split(":")[1])
            if 0 <= idx <= 8 and state["board"][idx] == " ":
                state["board"][idx] = state["turn"]
                state["last_player"] = user
                state["winner"] = check_winner(state["board"])
                if not state["winner"]:
                    state["turn"] = "O" if state["turn"] == "X" else "X"
        except ValueError:
            pass

    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)

    board_md = render_board(state, repo)
    readme = open(README_FILE, "r").read() if os.path.exists(README_FILE) else ""

    if "<!-- TTT_START -->" in readme and "<!-- TTT_END -->" in readme:
        readme = re.sub(r"<!-- TTT_START -->.*?<!-- TTT_END -->", board_md, readme, flags=re.S)
    else:
        readme = readme.rstrip() + "\n\n" + board_md + "\n"

    with open(README_FILE, "w") as f:
        f.write(readme)

if __name__ == "__main__":
    main()
  
