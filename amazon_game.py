# Import Necessary Packages
import os
import tkinter as tk
import webbrowser
from tkinter import messagebox, simpledialog

import serpapi

# ---------- Settings ----------
# The API key lives in an environment variable so it never gets pushed to GitHub.
# Windows: run  setx SERPAPI_KEY "your-key"  in a terminal, then fully restart VS Code.
API_KEY = os.environ.get("SERPAPI_KEY")

# Colors and the shared tile style (change once here, applies everywhere)
BG = "#101B3B"
TILE_BG = "#233D77"
GOLD = "#F5C85B"
TILE_STYLE = dict(font=("Arial", 20, "bold"), fg=GOLD, bg=TILE_BG,
                  activebackground="#315DAA", activeforeground="white")

# Board columns: the key gets passed to scrape_amazon, the value is the header text
CATEGORIES = {
    "low": "CHEAPEST\nRESULT",
    "high": "MOST EXPENSIVE\nRESULT",
}
POINT_VALUES = [100, 200, 300, 400, 500]

# How close you have to get (without going over) for each tile.
# 0.75 means your guess has to be at least 75% of the actual price.
MIN_GUESS_RATIO = {100: 0.50, 200: 0.65, 300: 0.75, 400: 0.90, 500: 0.99}

scores = {1: 0, 2: 0}
current_team = 1


# ---------- Game logic ----------
def calculate_points(actual_price, guess, points):
    minimum_guess = actual_price * MIN_GUESS_RATIO[points]
    return points if minimum_guess <= guess <= actual_price else 0


# Searches Amazon and returns (title, price, link) for the cheapest ('low') or most expensive ('high') result
def scrape_amazon(search_string, category):
    if not API_KEY:
        raise RuntimeError("SERPAPI_KEY isn't set on this computer.")
    client = serpapi.Client(api_key=API_KEY)
    sort = "price-asc-rank" if category == "low" else "price-desc-rank"  # Setting the sort in API's terms
    results = client.search({
        "engine": "amazon",
        "k": search_string,
        "amazon_domain": "amazon.com",
        "s": sort,
    })
    # Skip listings that don't show a price
    for item in results.get("organic_results", []):
        if item.get("extracted_price"):
            return item.get("title", search_string), item["extracted_price"], item.get("link_clean")
    return None


def check_winner():
    if scores[1] > scores[2]:
        result = "Team 1 Wins!"
    elif scores[2] > scores[1]:
        result = "Team 2 Wins!"
    else:
        result = "It's a Tie!"
    messagebox.showinfo("Game Over", result)


def next_turn():
    global current_team
    current_team = 2 if current_team == 1 else 1
    turn_label.config(text=f"Team {current_team}'s Turn")


def select_question(category, points):
    product = simpledialog.askstring("Product Search", "Please enter a product:")
    if not product or not product.strip():
        return
    product = product.strip()

    # Look up the price before asking for a guess, so a failed search doesn't burn the team's guess
    window.config(cursor="watch")
    window.update()
    try:
        found = scrape_amazon(product, category)
    except Exception as error:
        messagebox.showerror("Search Failed", f"Couldn't search Amazon:\n{error}")
        return
    finally:
        window.config(cursor="")
    if found is None:
        messagebox.showwarning("No Results", f"No priced results for '{product}'. Try another search.")
        return
    title, actual_price, link = found

    which = "cheapest" if category == "low" else "most expensive"
    guess = simpledialog.askfloat(
        "Price Guess",
        f"What's the price of the {which} '{product}' on Amazon?",
        minvalue=0,  # tkinter rejects negative numbers for you
    )
    if guess is None:
        return

    earned_points = calculate_points(actual_price, guess, points)
    scores[current_team] += earned_points
    score_labels[current_team].config(text=str(scores[current_team]))

    if len(title) > 90:
        title = title[:90] + "..."
    open_listing = messagebox.askyesno(
        "Round Results",
        f"{title}\n\n"
        f"Actual Price: ${actual_price:,.2f}\n"
        f"Your Guess: ${guess:,.2f}\n"
        f"You earned {earned_points} points!\n\n"
        "Open the listing on Amazon?",
    )
    if open_listing and link:
        webbrowser.open(link)

    buttons[(category, points)].config(state="disabled", bg="#808080", disabledforeground="#D3D3D3")  
    if all(button["state"] == "disabled" for button in buttons.values()):
        turn_label.config(text="GAME OVER")
        check_winner()
    else:
        next_turn()


# ---------- Creating the UI ----------
window = tk.Tk()
window.title("Amazon Price Challenge")
window.geometry("900x600")
window.attributes("-fullscreen", True)
window.configure(bg=BG)
window.bind("<Escape>", lambda event: window.attributes("-fullscreen", False))

heading = tk.Label(window, text="AMAZON PRICE CHALLENGE", font=("Arial", 40, "bold"), fg=GOLD, bg=BG)
heading.pack(pady=(20, 5))
rules = tk.Label(window, text="CLOSEST PRICE WITHOUT GOING OVER", font=("Arial", 24, "bold"), fg="white", bg=BG)
rules.pack(pady=(0, 10))

# Instructions panel
instructions_frame = tk.Frame(window, bg= "#19294E", highlightbackground=GOLD, highlightthickness=1)
instructions_frame.pack(pady=10, padx=35, fill="x")
instructions_heading = tk.Label(instructions_frame,text="HOW TO PLAY", font=("Arial", 18, "bold"),fg=GOLD,bg="#19294E")
instructions_heading.pack(pady=(15,8))
instructions = tk.Label(instructions_frame, text="Step 1: Choose a category and point value.\n"
                        "Step 2: Pick a product and guess the price within the selected range without exceeding the actual price.\n"
                        "Higher points require a narrower margin of error!", font=("Arial", 14), fg="white", bg="#19294E", justify="center")
instructions.pack(pady=(0,15))


# Packed under the title (instead of placed dead-center) so the taller board can't overlap it
game_frame = tk.Frame(window, bg=BG)
game_frame.pack(pady=5)

score_frame = tk.Frame(game_frame, bg=BG)
score_frame.pack(pady=10)
score_labels = {}
for team in (1, 2):
    team_frame = tk.Frame(score_frame, bg=TILE_BG)
    team_frame.pack(side="left", padx=30)

    tk.Label(team_frame,text=f"TEAM {team}",font=("Arial", 16, "bold"),fg="white", bg=TILE_BG, width=12).pack(padx=15, pady=(10,0))

    score_labels[team] = tk.Label(team_frame, text=str(scores[team]), font=("Bahnschrift", 18, "bold"), fg=GOLD, bg=TILE_BG)
    score_labels[team].pack() #side="left", padx=70

    tk.Label(team_frame,text="POINTS",font=("Arial", 11), fg="#c2cde2",bg=TILE_BG).pack(pady=(0,10))

turn_label = tk.Label(game_frame, text=f"Team {current_team}'s Turn", font=("Impact", 26, "bold"), fg="white", bg=BG)
turn_label.pack(pady=8)

# The Jeopardy board: one column per category, one row per point value
board = tk.Frame(game_frame, bg=BG)
board.pack(pady=10)
buttons = {}

# Left column: how close each point value's guess has to be (pulled from MIN_GUESS_RATIO so it stays in sync)
tk.Label(board, text="ANSWER MUST\nBE WITHIN:", font=("Arial", 16, "bold"), fg="white", bg=BG).grid(
    row=0, column=0, padx=10, pady=(0, 10))
for row, points in enumerate(POINT_VALUES, start=1):
    margin = 1 - MIN_GUESS_RATIO[points]
    tk.Label(board, text=f"{margin:.0%}", font=("Arial", 20, "bold"), fg="white", bg=BG, width=12).grid(
        row=row, column=0, padx=10, pady=4, sticky="nsew")

for col, (category, header) in enumerate(CATEGORIES.items(), start=1):
    tk.Label(board, text=header, font=("Arial", 16, "bold"), fg="white", bg=BG).grid(
        row=0, column=col, padx=10, pady=(0, 10))
    for row, points in enumerate(POINT_VALUES, start=1):
        # c=category, p=points locks in this tile's values (otherwise every tile acts like the last one)
        button = tk.Button(board, text=str(points), width=12, **TILE_STYLE,
                           command=lambda c=category, p=points: select_question(c, p))
        button.grid(row=row, column=col, padx=10, pady=4)
        buttons[(category, points)] = button

window.mainloop()
