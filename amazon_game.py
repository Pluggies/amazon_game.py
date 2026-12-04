# Import Necessary Packages
import tkinter as tk
import serpapi
from tkinter import messagebox, simpledialog

# Creating the UI and defining certain settings
window = tk.Tk()
window.title("Amazon Price Challenge")
window.geometry("900x600")
window.attributes("-fullscreen", True)
window.configure(bg="#101B3B")
game_frame = tk.Frame(window, bg="#101B3B")
game_frame.place(relx=0.5, rely=0.5, anchor="center")
window.bind("<Escape>", lambda event: window.attributes("-fullscreen", False))


team1_score = 0
team2_score = 0
current_team = 1
def calculate_points(actual_price, guess, points):
    if points == 100:
        minimum_guess = actual_price * .50
    elif points == 200:
        minimum_guess = actual_price * 0.65    
    elif points == 300:
        minimum_guess = actual_price * 0.75
    elif points == 400:
        minimum_guess = actual_price * 0.90
    elif points == 500:
        minimum_guess = actual_price * 0.99
    else:
        return 0
    if minimum_guess <= guess <= actual_price:
        return points
    else:
        return 0


# Creating a callable Scrape Amazon function which takes the string that you are searching & sort low -> high or high -> low
def scrape_amazon(search_string, category):
    client = serpapi.Client(api_key="6cd46d5c7adb792cae2512cd0fc0da184c3a5657504b62e3b23fd293bc7fe106")
    
    if category == 'low':
        category = 'price-asc-rank' # Setting the sort in API's terms
    else:
        category = 'price-desc-rank' # Setting the sort in API's terms

    results = client.search({
    "engine": "amazon",
    "k": f"{search_string}",
    "amazon_domain": "amazon.com",
    "s": f"{category}"
    })
    organic_results = results["organic_results"]
    item = organic_results[0]
    string_price = item['price']
    float_price = item['extracted_price']
    product_link = item['link_clean']
    return string_price, float_price, product_link

    
def check_winner():
    if team1_score > team2_score:
        messagebox.showinfo("Game Over", "Team 1 Wins!")
    elif team2_score > team1_score:
        messagebox.showinfo("Game Over", "Team 2 Wins!")
    else:
        messagebox.showinfo("Game Over", "It's a Tie!")



def select_points(points):
    global team1_score, team2_score, current_team
    product = simpledialog.askstring("Product Search", "Enter a product:")
    if product is None or product.strip() == "":
        return
    messagebox.showinfo("Product Selected", product)
    guess = simpledialog.askfloat("Price Guess", "What is your lowest price guess?")
    if guess is None:
        return
    if guess < 0:
        messagebox.showwarning("Invalid Guess", "Please enter a positive price.")
        return
    messagebox.showinfo("Your Guess", f"You guessed ${guess:.2f}")  
    
    # HERE connect to Amazon Code
    actual_price = 100
    
    
    earned_points = calculate_points(actual_price, guess, points)
    if current_team == 1:
        team1_score = team1_score + earned_points
        score1_label.config(text=f"Team 1: {team1_score}")
    else:
        team2_score = team2_score + earned_points
        score2_label.config(text=f"Team 2: {team2_score}")
    messagebox.showinfo(
    "Round Results",
    f"Actual Price: ${actual_price:.2f}\n"
    f"Your Guess: ${guess:.2f}\n"
    f"You earned {earned_points} points!"
)
    if current_team == 1:
        current_team = 2
    else:
        current_team = 1
    turn_label.config(text=f"Team {current_team}'s Turn")
    buttons[points].config(state="disabled")
    if all(button["state"] == "disabled" for button in buttons.values()):
        turn_label.config(text="GAME OVER")
        check_winner()



# Code to create the game, attach it's interactions and get it functioning
heading = tk.Label(window, text="AMAZON PRICE CHALLENGE", font=("Arial", 40, "bold"), fg="#F5C85B", bg="#101B3B")
heading.pack(pady=30)
category = tk.Label(window, text="CLOSEST PRICE WITHOUT GOING OVER", font=("Arial", 30, "bold"),  fg="white", bg="#101B3B")
category.pack(pady=15)
score_frame = tk.Frame(game_frame, bg="#101B3B")
score_frame.pack(pady=20)
score1_label = tk.Label(score_frame, text=f"Team 1: {team1_score}", font=("Arial", 18),   fg="#F5C85B", bg="#233D77",padx=35, pady=25)
score1_label.pack(side='left',padx=70)
score2_label = tk.Label(score_frame, text=f"Team 2: {team2_score}", font=("Arial", 18),  fg="#F5C85B", bg="#233D77",padx=35, pady=25)
score2_label.pack(side='left',padx=70)
turn_label = tk.Label(game_frame, text=f"Team {current_team}'s Turn", font=("Arial", 18, "bold"),   fg="white", bg="#101B3B")
turn_label.pack(pady=15)
button_frame = tk.Frame(game_frame, bg="#101B3B")
button_frame.pack(pady=20)
button100 = tk.Button(button_frame, text="100", font=("Arial", 20, "bold"), fg="#F5C85B", bg="#233D77", activebackground="#315DAA", activeforeground="white", width=12, command=lambda: select_points(100))
button100.pack(side='left',padx=5)
button200 = tk.Button(button_frame, text="200",font=("Arial", 20, "bold"),fg="#F5C85B", bg="#233D77", activebackground="#315DAA", activeforeground="white", width=12, command=lambda: select_points(200))
button200.pack(side="left", padx=5)
button300 = tk.Button(button_frame, text="300",font=("Arial", 20, "bold"),fg="#F5C85B", bg="#233D77", activebackground="#315DAA", activeforeground="white", width=12,command=lambda: select_points(300))
button300.pack(side="left", padx=5)
button400 = tk.Button(button_frame, text="400",font=("Arial", 20, "bold"),fg="#F5C85B", bg="#233D77", activebackground="#315DAA", activeforeground="white", width=12,command=lambda: select_points(400))
button400.pack(side="left", padx=5)
button500 = tk.Button(button_frame, text="500",font=("Arial", 20, "bold"),fg="#F5C85B", bg="#233D77", activebackground="#315DAA", activeforeground="white", width=12,command=lambda: select_points(500))
button500.pack(side="left", padx=5)
buttons = {100: button100,200: button200,300: button300,400: button400,500: button500}
window.mainloop()