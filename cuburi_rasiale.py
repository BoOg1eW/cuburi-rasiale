import tkinter as tk
from tkinter import messagebox
import random

class ColorMatchGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Color Matching Game")
        self.root.geometry("800x600")
        
        # Define colors
        self.colors = ["red", "blue", "green", "yellow", "purple", "brown"]
        
        # Game state
        self.player1_score = tk.IntVar(value=0)
        self.player2_score = tk.IntVar(value=0)
        self.color_sequence = []
        self.current_index = 0
        self.game_active = False
        
        # Player button references
        self.player1_buttons = []
        self.player2_buttons = []
        self.player1_colors = []
        self.player2_colors = []
        
        self.create_widgets()
        self.initialize_grids()
    
    def create_widgets(self):
        # Main container
        main_frame = tk.Frame(self.root, bg="lightgray")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Top frame for players
        players_frame = tk.Frame(main_frame, bg="lightgray")
        players_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        
        # Player 1 frame
        player1_frame = tk.LabelFrame(players_frame, text="Player 1", font=("Arial", 14, "bold"), bg="lightgray")
        player1_frame.pack(side=tk.LEFT, padx=20, pady=10, expand=True)
        
        # Player 1 score
        score1_label = tk.Label(player1_frame, text="Score:", font=("Arial", 12), bg="lightgray")
        score1_label.pack()
        score1_display = tk.Label(player1_frame, textvariable=self.player1_score, font=("Arial", 20, "bold"), bg="lightgray")
        score1_display.pack()
        
        # Player 1 grid (2x3)
        grid1_frame = tk.Frame(player1_frame, bg="lightgray")
        grid1_frame.pack(pady=10)
        
        for i in range(2):
            for j in range(3):
                btn = tk.Button(grid1_frame, text="", width=10, height=5, state=tk.DISABLED,
                               command=lambda p=1, idx=i*3+j: self.on_color_click(p, idx))
                btn.grid(row=i, column=j, padx=5, pady=5)
                self.player1_buttons.append(btn)
        
        # Player 2 frame
        player2_frame = tk.LabelFrame(players_frame, text="Player 2", font=("Arial", 14, "bold"), bg="lightgray")
        player2_frame.pack(side=tk.RIGHT, padx=20, pady=10, expand=True)
        
        # Player 2 score
        score2_label = tk.Label(player2_frame, text="Score:", font=("Arial", 12), bg="lightgray")
        score2_label.pack()
        score2_display = tk.Label(player2_frame, textvariable=self.player2_score, font=("Arial", 20, "bold"), bg="lightgray")
        score2_display.pack()
        
        # Player 2 grid (2x3)
        grid2_frame = tk.Frame(player2_frame, bg="lightgray")
        grid2_frame.pack(pady=10)
        
        for i in range(2):
            for j in range(3):
                btn = tk.Button(grid2_frame, text="", width=10, height=5, state=tk.DISABLED,
                               command=lambda p=2, idx=i*3+j: self.on_color_click(p, idx))
                btn.grid(row=i, column=j, padx=5, pady=5)
                self.player2_buttons.append(btn)
        
        # Control frame at bottom
        control_frame = tk.Frame(main_frame, bg="lightgray")
        control_frame.pack(side=tk.BOTTOM, pady=20)
        
        # Big square (color display)
        self.color_display = tk.Label(control_frame, text="Press Start", width=20, height=8,
                                      bg="white", relief=tk.RAISED, bd=5, font=("Arial", 16, "bold"))
        self.color_display.pack(pady=10)
        
        # Buttons frame
        buttons_frame = tk.Frame(control_frame, bg="lightgray")
        buttons_frame.pack()
        
        self.start_button = tk.Button(buttons_frame, text="Start", font=("Arial", 14), 
                                      command=self.start_game, bg="green", fg="white", width=10)
        self.start_button.pack(side=tk.LEFT, padx=10)
        
        self.restart_button = tk.Button(buttons_frame, text="Restart", font=("Arial", 14),
                                       command=self.restart_game, bg="orange", fg="white", width=10)
        self.restart_button.pack(side=tk.LEFT, padx=10)
    
    def initialize_grids(self):
        # Randomize colors for both players
        self.player1_colors = random.sample(self.colors, 6)
        self.player2_colors = random.sample(self.colors, 6)
        
        # Set button colors
        for i, btn in enumerate(self.player1_buttons):
            btn.config(bg=self.player1_colors[i], state=tk.DISABLED)
        
        for i, btn in enumerate(self.player2_buttons):
            btn.config(bg=self.player2_colors[i], state=tk.DISABLED)
    
    def start_game(self):
        # Disable start button
        self.start_button.config(state=tk.DISABLED)
        self.game_active = True
        
        # Generate random sequence for the big square
        self.color_sequence = random.sample(self.colors, 6)
        self.current_index = 0
        
        # Enable player grids
        self.enable_grids()
        
        # Show first color
        self.show_current_color()
    
    def show_current_color(self):
        if self.current_index < len(self.color_sequence):
            current_color = self.color_sequence[self.current_index]
            self.color_display.config(bg=current_color, text=current_color.upper())
        else:
            self.end_game()
    
    def enable_grids(self):
        for i, btn in enumerate(self.player1_buttons):
            if btn['bg'] != 'gray':  # Only enable if not already used
                btn.config(state=tk.NORMAL)
        
        for i, btn in enumerate(self.player2_buttons):
            if btn['bg'] != 'gray':  # Only enable if not already used
                btn.config(state=tk.NORMAL)
    
    def disable_grids(self):
        for btn in self.player1_buttons:
            btn.config(state=tk.DISABLED)
        for btn in self.player2_buttons:
            btn.config(state=tk.DISABLED)
    
    def on_color_click(self, player, button_index):
        if not self.game_active:
            return
        
        # Get the current target color
        current_color = self.color_sequence[self.current_index]
        
        # Get the clicked button's color
        if player == 1:
            clicked_color = self.player1_colors[button_index]
        else:
            clicked_color = self.player2_colors[button_index]
        
        # Check if it matchess
        if clicked_color == current_color:
            # Award point
            if player == 1:
                self.player1_score.set(self.player1_score.get() + 1)
            else:
                self.player2_score.set(self.player2_score.get() + 1)
            
            # Disable grids
            self.disable_grids()
            
            # Remove color from both grids
            self.remove_color_from_grids(current_color)
            
            # Move to next color after delay
            self.root.after(500, self.next_color)
    
    def remove_color_from_grids(self, color):
        # Remove from player 1 grid
        for i, btn_color in enumerate(self.player1_colors):
            if btn_color == color:
                self.player1_buttons[i].config(bg='gray', state=tk.DISABLED)
        
        # Remove from player 2 grid
        for i, btn_color in enumerate(self.player2_colors):
            if btn_color == color:
                self.player2_buttons[i].config(bg='gray', state=tk.DISABLED)
    
    def next_color(self):
        self.current_index += 1
        
        if self.current_index < len(self.color_sequence):
            # Show next color
            self.show_current_color()
            # Re-enable grids
            self.enable_grids()
        else:
            # Game over
            self.end_game()
    
    def end_game(self):
        self.game_active = False
        self.color_display.config(bg='white', text='Game Over!')
        self.disable_grids()
        
        # Determine winner
        score1 = self.player1_score.get()
        score2 = self.player2_score.get()
        
        if score1 > score2:
            winner = "Player 1 Wins!"
        elif score2 > score1:
            winner = "Player 2 Wins!"
        else:
            winner = "It's a Tie!"
        
        messagebox.showinfo("Game Over", f"{winner}\nPlayer 1: {score1}\nPlayer 2: {score2}")
        self.start_button.config(state=tk.NORMAL)
    
    def restart_game(self):
        # Reset scores
        self.player1_score.set(0)
        self.player2_score.set(0)
        
        # Reset game state
        self.game_active = False
        self.current_index = 0
        self.color_sequence = []
        
        # Reset big square
        self.color_display.config(bg='white', text='Press Start')
        
        # Re-initialize grids with new random colors
        self.initialize_grids()
        
        # Enable start button
        self.start_button.config(state=tk.NORMAL)

if __name__ == "__main__":
    root = tk.Tk()
    game = ColorMatchGame(root)
    root.mainloop()