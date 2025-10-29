import tkinter as tk
import random

class ColorMatchGame:
    def __init__(self, root):
        self.root = root
        self.root.title("⚡ Color Match Arena ⚡")

        # Get screen dimensions
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()

        # Set window to 90% of screen size with minimum constraints
        window_width = max(1200, int(screen_width * 0.9))
        window_height = max(800, int(screen_height * 0.9))

        # Center the window
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2

        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
        self.root.configure(bg="#0a0e27")
        self.root.minsize(1000, 700)

        # Define colors
        self.colors = ["#FF3366", "#00F5FF", "#00FF88", "#FFE500", "#B84EFF", "#FF6B35"]
        self.color_names = ["RED", "CYAN", "GREEN", "YELLOW", "PURPLE", "ORANGE"]

        # Game state
        self.player1_score = tk.IntVar(value=0)
        self.player2_score = tk.IntVar(value=0)
        self.color_sequence = []
        self.current_index = 0
        self.game_active = False
        self.pulse_state = 0

        self.player1_buttons = []
        self.player2_buttons = []
        self.player1_colors = []
        self.player2_colors = []

        # Limit switches (GPIO placeholders)
        self.player1_limit_switches = [17, 27, 22, 23, 24, 25]
        self.player2_limit_switches = [5, 6, 13, 19, 26, 21]

        self.create_widgets()
        self.initialize_grids()
        self.animate_title()

        self.root.bind('<Configure>', self.on_window_resize)

    def on_window_resize(self, event):
        if event.widget == self.root:
            width = self.root.winfo_width()
            scale = max(0.7, min(1.2, width / 1400))
            title_size = int(42 * scale)
            self.title_label.config(font=("Arial", title_size, "bold"))

    def create_widgets(self):
        main_frame = tk.Frame(self.root, bg="#0a0e27")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Header
        header_frame = tk.Frame(main_frame, bg="#1a1f3a")
        header_frame.pack(fill=tk.X, pady=(0, 5))

        title_container = tk.Frame(header_frame, bg="#1a1f3a")
        title_container.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        self.title_label = tk.Label(title_container, text="COLOR MATCH ARENA",
                                    font=("Arial", 42, "bold"),
                                    bg="#1a1f3a", fg="#00f5ff")
        self.title_label.pack(pady=15)

        subtitle = tk.Label(title_container, text="⚡ SPEED • ACCURACY • VICTORY ⚡",
                            font=("Arial", 12), bg="#1a1f3a", fg="#ff3366")
        subtitle.pack(pady=(0, 10))

        # Game area
        game_frame = tk.Frame(main_frame, bg="#0a0e27")
        game_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)

        game_frame.grid_columnconfigure(0, weight=2)
        game_frame.grid_columnconfigure(1, weight=1)
        game_frame.grid_columnconfigure(2, weight=2)
        game_frame.grid_rowconfigure(0, weight=1)

        # PLAYER 1 (Human)
        p1_container = tk.Frame(game_frame, bg="#0a0e27")
        p1_container.grid(row=0, column=0, sticky="nsew", padx=10, pady=5)

        p1_outer = tk.Frame(p1_container, bg="#ff1744", relief=tk.RAISED, bd=0)
        p1_outer.pack(fill=tk.X, pady=(0, 10))

        p1_header = tk.Frame(p1_outer, bg="#d50000")
        p1_header.pack(fill=tk.BOTH, padx=3, pady=3)

        p1_label_frame = tk.Frame(p1_header, bg="#d50000")
        p1_label_frame.pack(expand=True, pady=10)

        p1_title = tk.Label(p1_label_frame, text="HUMAN",
                            font=("Arial", 24, "bold"), bg="#d50000", fg="white")
        p1_title.pack()

        p1_score_frame = tk.Frame(p1_label_frame, bg="#ff1744", relief=tk.RAISED, bd=3)
        p1_score_frame.pack(pady=5)

        tk.Label(p1_score_frame, text="SCORE", font=("Arial", 9, "bold"),
                 bg="#ff1744", fg="white").pack()
        self.p1_score_display = tk.Label(p1_score_frame, textvariable=self.player1_score,
                                         font=("Arial", 32, "bold"), bg="#ff1744",
                                         fg="#FFD700", width=3)
        self.p1_score_display.pack(padx=15, pady=5)

        # Player 1 grid
        grid1_outer = tk.Frame(p1_container, bg="#1a1f3a", relief=tk.RIDGE, bd=4)
        grid1_outer.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)

        grid1_frame = tk.Frame(grid1_outer, bg="#0a0e27")
        grid1_frame.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)

        for i in range(2):
            grid1_frame.grid_rowconfigure(i, weight=1)
        for j in range(3):
            grid1_frame.grid_columnconfigure(j, weight=1)

        for i in range(2):
            for j in range(3):
                idx = i*3+j
                btn_outer = tk.Frame(grid1_frame, bg="#1a1f3a", relief=tk.RIDGE, bd=2)
                btn_outer.grid(row=i, column=j, padx=8, pady=8, sticky="nsew")
                btn_frame = tk.Frame(btn_outer, bg="#0f1419", relief=tk.RAISED, bd=3)
                btn_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
                btn = tk.Button(btn_frame, font=("Arial", 9, "bold"),
                                relief=tk.FLAT, bd=0, state=tk.DISABLED,
                                cursor="hand2", fg="white",
                                activeforeground="white",
                                command=lambda p=1, index=idx: self.on_color_click(p, index))
                btn.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
                self.player1_buttons.append(btn)

        # CENTER AREA
        center_container = tk.Frame(game_frame, bg="#0a0e27")
        center_container.grid(row=0, column=1, sticky="nsew", padx=10, pady=5)

        vs_outer = tk.Frame(center_container, bg="#ff3366", relief=tk.RAISED, bd=3)
        vs_outer.pack(pady=10)
        vs_inner = tk.Frame(vs_outer, bg="#0a0e27")
        vs_inner.pack(padx=3, pady=3)
        self.vs_label = tk.Label(vs_inner, text="⚔ VS ⚔", font=("Arial", 28, "bold"),
                                 bg="#0a0e27", fg="#00f5ff")
        self.vs_label.pack(padx=15, pady=8)

        display_container = tk.Frame(center_container, bg="#0a0e27")
        display_container.pack(expand=True, fill=tk.BOTH, pady=15)
        display_outer1 = tk.Frame(display_container, bg="#00f5ff", relief=tk.RAISED, bd=4)
        display_outer1.pack(expand=True, fill=tk.BOTH)
        display_outer2 = tk.Frame(display_outer1, bg="#1a1f3a", relief=tk.RIDGE, bd=3)
        display_outer2.pack(expand=True, fill=tk.BOTH, padx=3, pady=3)
        display_inner = tk.Frame(display_outer2, bg="#0f1419", relief=tk.SUNKEN, bd=4)
        display_inner.pack(expand=True, fill=tk.BOTH, padx=3, pady=3)

        self.color_display = tk.Label(display_inner, text="PRESS\nSTART\nTO PLAY",
                                      font=("Arial", 18, "bold"),
                                      bg="#0a0e27", fg="#00f5ff")
        self.color_display.pack(expand=True, fill=tk.BOTH, padx=8, pady=8)

        btn_container = tk.Frame(center_container, bg="#0a0e27")
        btn_container.pack(pady=10)

        start_outer = tk.Frame(btn_container, bg="#00ff88", relief=tk.RAISED, bd=3)
        start_outer.pack(pady=8)
        self.start_button = tk.Button(start_outer, text="▶ START GAME",
                                      font=("Arial", 16, "bold"),
                                      command=self.start_game, bg="#00cc6a", fg="white",
                                      activebackground="#00ff88", activeforeground="white",
                                      relief=tk.FLAT, bd=0, cursor="hand2")
        self.start_button.pack(padx=2, pady=2, ipadx=20, ipady=10)

        restart_outer = tk.Frame(btn_container, bg="#ff6b35", relief=tk.RAISED, bd=3)
        restart_outer.pack(pady=8)
        self.restart_button = tk.Button(restart_outer, text="↻ RESTART",
                                        font=("Arial", 16, "bold"),
                                        command=self.restart_game, bg="#e64a19", fg="white",
                                        activebackground="#ff6b35", activeforeground="white",
                                        relief=tk.FLAT, bd=0, cursor="hand2")
        self.restart_button.pack(padx=2, pady=2, ipadx=20, ipady=10)

        # PLAYER 2 (RoboArm)
        p2_container = tk.Frame(game_frame, bg="#0a0e27")
        p2_container.grid(row=0, column=2, sticky="nsew", padx=10, pady=5)

        p2_outer = tk.Frame(p2_container, bg="#00b8ff", relief=tk.RAISED, bd=0)
        p2_outer.pack(fill=tk.X, pady=(0, 10))

        p2_header = tk.Frame(p2_outer, bg="#0091ea")
        p2_header.pack(fill=tk.BOTH, padx=3, pady=3)

        p2_label_frame = tk.Frame(p2_header, bg="#0091ea")
        p2_label_frame.pack(expand=True, pady=10)

        p2_title = tk.Label(p2_label_frame, text="ROBOARM",
                            font=("Arial", 24, "bold"), bg="#0091ea", fg="white")
        p2_title.pack()

        p2_score_frame = tk.Frame(p2_label_frame, bg="#00b8ff", relief=tk.RAISED, bd=3)
        p2_score_frame.pack(pady=5)

        tk.Label(p2_score_frame, text="SCORE", font=("Arial", 9, "bold"),
                 bg="#00b8ff", fg="white").pack()
        self.p2_score_display = tk.Label(p2_score_frame, textvariable=self.player2_score,
                                         font=("Arial", 32, "bold"), bg="#00b8ff",
                                         fg="#FFD700", width=3)
        self.p2_score_display.pack(padx=15, pady=5)

        # Player 2 grid
        grid2_outer = tk.Frame(p2_container, bg="#1a1f3a", relief=tk.RIDGE, bd=4)
        grid2_outer.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)
        grid2_frame = tk.Frame(grid2_outer, bg="#0a0e27")
        grid2_frame.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)
        for i in range(2):
            grid2_frame.grid_rowconfigure(i, weight=1)
        for j in range(3):
            grid2_frame.grid_columnconfigure(j, weight=1)
        for i in range(2):
            for j in range(3):
                idx = i*3+j
                btn_outer = tk.Frame(grid2_frame, bg="#1a1f3a", relief=tk.RIDGE, bd=2)
                btn_outer.grid(row=i, column=j, padx=8, pady=8, sticky="nsew")
                btn_frame = tk.Frame(btn_outer, bg="#0f1419", relief=tk.RAISED, bd=3)
                btn_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
                btn = tk.Button(btn_frame, font=("Arial", 9, "bold"),
                                relief=tk.FLAT, bd=0, state=tk.DISABLED,
                                cursor="hand2", fg="white",
                                activeforeground="white",
                                command=lambda p=2, index=idx: self.on_color_click(p, index))
                btn.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
                self.player2_buttons.append(btn)

        footer = tk.Frame(main_frame, bg="#1a1f3a")
        footer.pack(fill=tk.X, side=tk.BOTTOM)
        tk.Label(footer, text="Lift the cube to select your color • First to match wins the point!",
                 font=("Arial", 10), bg="#1a1f3a", fg="#00f5ff").pack(pady=10)

    def animate_title(self):
        colors = ["#00f5ff", "#ff3366", "#00ff88", "#ffe500"]
        self.title_label.config(fg=colors[self.pulse_state % len(colors)])
        self.pulse_state += 1
        self.root.after(800, self.animate_title)

    def initialize_grids(self):
        indices = list(range(6))
        self.player1_colors = random.sample(indices, 6)
        self.player2_colors = random.sample(indices, 6)
        for i, btn in enumerate(self.player1_buttons):
            color_idx = self.player1_colors[i]
            btn.config(bg=self.colors[color_idx],
                       activebackground=self.colors[color_idx],
                       text=f"GPIO\n{self.player1_limit_switches[i]}", state=tk.DISABLED)
        for i, btn in enumerate(self.player2_buttons):
            color_idx = self.player2_colors[i]
            btn.config(bg=self.colors[color_idx],
                       activebackground=self.colors[color_idx],
                       text=f"GPIO\n{self.player2_limit_switches[i]}", state=tk.DISABLED)

    def start_game(self):
        self.start_button.config(state=tk.DISABLED)
        self.start_button.master.config(bg="#555555")
        self.game_active = True
        self.color_sequence = random.sample(list(range(6)), 6)
        self.current_index = 0
        self.enable_grids()
        self.show_current_color()
        self.flash_display()

    def flash_display(self, count=0):
        if count < 3:
            current_bg = self.color_display['bg']
            self.color_display.config(bg="#ffffff" if current_bg != "#ffffff" else "#0a0e27")
            self.root.after(100, lambda: self.flash_display(count + 1))
        else:
            self.show_current_color()

    def show_current_color(self):
        if self.current_index < len(self.color_sequence):
            color_idx = self.color_sequence[self.current_index]
            current_color = self.colors[color_idx]
            color_name = self.color_names[color_idx]
            self.color_display.config(bg=current_color, text=color_name, fg="white",
                                      font=("Arial", 24, "bold"))
        else:
            self.end_game()

    def enable_grids(self):
        for btn in self.player1_buttons + self.player2_buttons:
            btn.config(state=tk.NORMAL)

    def disable_grids(self):
        for btn in self.player1_buttons + self.player2_buttons:
            btn.config(state=tk.DISABLED)

    def on_color_click(self, player, button_index):
        if not self.game_active:
            return
        current_color_idx = self.color_sequence[self.current_index]
        clicked_idx = self.player1_colors[button_index] if player == 1 else self.player2_colors[button_index]
        if clicked_idx == current_color_idx:
            if player == 1:
                self.player1_score.set(self.player1_score.get() + 1)
                self.animate_score(self.p1_score_display)
            else:
                self.player2_score.set(self.player2_score.get() + 1)
                self.animate_score(self.p2_score_display)
            self.disable_grids()
            self.remove_color_from_grids(current_color_idx)
            self.root.after(600, self.next_color)

    def animate_score(self, label, count=0):
        if count < 4:
            scale = 1.2 if count % 2 == 0 else 1.0
            size = int(32 * scale)
            label.config(font=("Arial", size, "bold"))
            self.root.after(100, lambda: self.animate_score(label, count + 1))

    def remove_color_from_grids(self, color_idx):
        for i, btn_color_idx in enumerate(self.player1_colors):
            if btn_color_idx == color_idx:
                self.player1_buttons[i].config(bg='#1a1f3a', text="✓", fg="#00ff88", state=tk.DISABLED)
        for i, btn_color_idx in enumerate(self.player2_colors):
            if btn_color_idx == color_idx:
                self.player2_buttons[i].config(bg='#1a1f3a', text="✓", fg="#00ff88", state=tk.DISABLED)

    def next_color(self):
        self.current_index += 1
        if self.current_index < len(self.color_sequence):
            self.show_current_color()
            self.enable_grids()
        else:
            self.end_game()

    # --- NEW END GAME SECTION ---
    def end_game(self):
        self.game_active = False
        self.disable_grids()

        p1 = self.player1_score.get()
        p2 = self.player2_score.get()
        if p1 > p2:
            winner_text = "⚙️ HUMAN WINS!"
            winner_color = "#00b8ff"
            bg_start = "#0a1d27"
            bg_target = "#030033"
        elif p2 > p1:
            winner_text = "🤖 ROBOARM WINS!"
            winner_color = "#ff0037"
            bg_start = "#270a0e"
            bg_target = "#590015"
        else:
            winner_text = "🤝 DRAW!"
            winner_color = "#ffd700"
            bg_start = "#0a0e27"
            bg_target = "#333300"

        overlay = tk.Frame(self.root, bg=bg_start)
        overlay.place(relx=0, rely=0, relwidth=1, relheight=1)

        winner_label = tk.Label(
            overlay, text=winner_text, font=("Arial", 60, "bold"),
            fg=winner_color, bg=bg_start
        )
        winner_label.pack(expand=True)

        score_text = f"FINAL SCORE\nHUMAN: {p1}   |   ROBOARM: {p2}"
        score_label = tk.Label(
            overlay, text=score_text, font=("Arial", 22, "bold"),
            fg="#00f5ff", bg=bg_start
        )
        score_label.pack()

        restart_button = tk.Button(
            overlay, text="↻ PLAY AGAIN", font=("Arial", 20, "bold"),
            bg=winner_color, fg="white", activebackground=winner_color,
            activeforeground="white", relief=tk.FLAT, bd=0, cursor="hand2",
            command=lambda: self._reset_after_game(overlay)
        )
        restart_button.pack(pady=30, ipadx=20, ipady=10)

        self.animate_glow(winner_label, winner_color)
        self.fade_background(overlay, bg_start, bg_target, 0)

    def animate_glow(self, label, color, step=0):
        glow_levels = [0.7, 0.85, 1.0, 0.85, 0.7]
        idx = step % len(glow_levels)
        scale = glow_levels[idx]
        r, g, b = self.hex_to_rgb(color)
        glow_color = f'#{int(r * scale):02x}{int(g * scale):02x}{int(b * scale):02x}'
        label.config(fg=glow_color)
        self.root.after(150, lambda: self.animate_glow(label, color, step + 1))

    def fade_background(self, frame, start_color, end_color, step):
        steps = 20
        if step <= steps:
            start_rgb = self.hex_to_rgb(start_color)
            end_rgb = self.hex_to_rgb(end_color)
            r = int(start_rgb[0] + (end_rgb[0] - start_rgb[0]) * step / steps)
            g = int(start_rgb[1] + (end_rgb[1] - start_rgb[1]) * step / steps)
            b = int(start_rgb[2] + (end_rgb[2] - start_rgb[2]) * step / steps)
            frame.config(bg=f'#{r:02x}{g:02x}{b:02x}')
            for widget in frame.winfo_children():
                widget.config(bg=f'#{r:02x}{g:02x}{b:02x}')
            self.root.after(50, lambda: self.fade_background(frame, start_color, end_color, step + 1))

    def hex_to_rgb(self, hex_color):
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

    def _reset_after_game(self, overlay):
        overlay.destroy()
        self.restart_game()

    def restart_game(self):
        self.player1_score.set(0)
        self.player2_score.set(0)
        self.initialize_grids()
        self.start_button.config(state=tk.NORMAL)
        self.start_button.master.config(bg="#00cc6a")
        self.color_display.config(bg="#0a0e27", text="PRESS\nSTART\nTO PLAY", fg="#00f5ff")

if __name__ == "__main__":
    root = tk.Tk()
    app = ColorMatchGame(root)
    root.mainloop()
    
    
#       git config --global user.email "you@example.com"
#   git config --global user.name "Your Name"





# # # # # import tkinter as tk
# # # # # import random

# # # # # class ColorMatchGame:
# # # # #     def __init__(self, root):
# # # # #         self.root = root
# # # # #         self.root.title("⚡ Color Match Arena ⚡")

# # # # #         # Get screen dimensions
# # # # #         screen_width = self.root.winfo_screenwidth()
# # # # #         screen_height = self.root.winfo_screenheight()

# # # # #         # Set window to 90% of screen size with minimum constraints
# # # # #         window_width = max(1200, int(screen_width * 0.9))
# # # # #         window_height = max(800, int(screen_height * 0.9))

# # # # #         # Center the window
# # # # #         x = (screen_width - window_width) // 2
# # # # #         y = (screen_height - window_height) // 2

# # # # #         self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
# # # # #         self.root.configure(bg="#0a0e27")
# # # # #         self.root.minsize(1000, 700)

# # # # #         # Define colors
# # # # #         self.colors = ["#FF3366", "#00F5FF", "#00FF88", "#FFE500", "#B84EFF", "#FF6B35"]
# # # # #         self.color_names = ["RED", "CYAN", "GREEN", "YELLOW", "PURPLE", "ORANGE"]

# # # # #         # Game state
# # # # #         self.player1_score = tk.IntVar(value=0)
# # # # #         self.player2_score = tk.IntVar(value=0)
# # # # #         self.color_sequence = []
# # # # #         self.current_index = 0
# # # # #         self.game_active = False
# # # # #         self.pulse_state = 0

# # # # #         self.player1_buttons = []
# # # # #         self.player2_buttons = []
# # # # #         self.player1_colors = []
# # # # #         self.player2_colors = []

# # # # #         # Limit switches (GPIO placeholders)
# # # # #         self.player1_limit_switches = [17, 27, 22, 23, 24, 25]
# # # # #         self.player2_limit_switches = [5, 6, 13, 19, 26, 21]

# # # # #         self.create_widgets()
# # # # #         self.initialize_grids()
# # # # #         self.animate_title()

# # # # #         self.root.bind('<Configure>', self.on_window_resize)

# # # # #     def on_window_resize(self, event):
# # # # #         if event.widget == self.root:
# # # # #             width = self.root.winfo_width()
# # # # #             scale = max(0.7, min(1.2, width / 1400))
# # # # #             title_size = int(42 * scale)
# # # # #             self.title_label.config(font=("Arial", title_size, "bold"))

# # # # #     def create_widgets(self):
# # # # #         main_frame = tk.Frame(self.root, bg="#0a0e27")
# # # # #         main_frame.pack(fill=tk.BOTH, expand=True)

# # # # #         # Header
# # # # #         header_frame = tk.Frame(main_frame, bg="#1a1f3a")
# # # # #         header_frame.pack(fill=tk.X, pady=(0, 5))

# # # # #         title_container = tk.Frame(header_frame, bg="#1a1f3a")
# # # # #         title_container.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

# # # # #         self.title_label = tk.Label(title_container, text="COLOR MATCH ARENA",
# # # # #                                     font=("Arial", 42, "bold"),
# # # # #                                     bg="#1a1f3a", fg="#00f5ff")
# # # # #         self.title_label.pack(pady=15)

# # # # #         subtitle = tk.Label(title_container, text="⚡ SPEED • ACCURACY • VICTORY ⚡",
# # # # #                             font=("Arial", 12), bg="#1a1f3a", fg="#ff3366")
# # # # #         subtitle.pack(pady=(0, 10))

# # # # #         # Game area
# # # # #         game_frame = tk.Frame(main_frame, bg="#0a0e27")
# # # # #         game_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)

# # # # #         game_frame.grid_columnconfigure(0, weight=2)
# # # # #         game_frame.grid_columnconfigure(1, weight=1)
# # # # #         game_frame.grid_columnconfigure(2, weight=2)
# # # # #         game_frame.grid_rowconfigure(0, weight=1)

# # # # #         # PLAYER 1 (Human)
# # # # #         p1_container = tk.Frame(game_frame, bg="#0a0e27")
# # # # #         p1_container.grid(row=0, column=0, sticky="nsew", padx=10, pady=5)

# # # # #         p1_outer = tk.Frame(p1_container, bg="#ff1744", relief=tk.RAISED, bd=0)
# # # # #         p1_outer.pack(fill=tk.X, pady=(0, 10))

# # # # #         p1_header = tk.Frame(p1_outer, bg="#d50000")
# # # # #         p1_header.pack(fill=tk.BOTH, padx=3, pady=3)

# # # # #         p1_label_frame = tk.Frame(p1_header, bg="#d50000")
# # # # #         p1_label_frame.pack(expand=True, pady=10)

# # # # #         p1_title = tk.Label(p1_label_frame, text="HUMAN",
# # # # #                             font=("Arial", 24, "bold"), bg="#d50000", fg="white")
# # # # #         p1_title.pack()

# # # # #         p1_score_frame = tk.Frame(p1_label_frame, bg="#ff1744", relief=tk.RAISED, bd=3)
# # # # #         p1_score_frame.pack(pady=5)

# # # # #         tk.Label(p1_score_frame, text="SCORE", font=("Arial", 9, "bold"),
# # # # #                  bg="#ff1744", fg="white").pack()
# # # # #         self.p1_score_display = tk.Label(p1_score_frame, textvariable=self.player1_score,
# # # # #                                          font=("Arial", 32, "bold"), bg="#ff1744",
# # # # #                                          fg="#FFD700", width=3)
# # # # #         self.p1_score_display.pack(padx=15, pady=5)

# # # # #         # Player 1 grid
# # # # #         grid1_outer = tk.Frame(p1_container, bg="#1a1f3a", relief=tk.RIDGE, bd=4)
# # # # #         grid1_outer.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)

# # # # #         grid1_frame = tk.Frame(grid1_outer, bg="#0a0e27")
# # # # #         grid1_frame.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)

# # # # #         for i in range(2):
# # # # #             grid1_frame.grid_rowconfigure(i, weight=1)
# # # # #         for j in range(3):
# # # # #             grid1_frame.grid_columnconfigure(j, weight=1)

# # # # #         for i in range(2):
# # # # #             for j in range(3):
# # # # #                 idx = i*3+j
# # # # #                 btn_outer = tk.Frame(grid1_frame, bg="#1a1f3a", relief=tk.RIDGE, bd=2)
# # # # #                 btn_outer.grid(row=i, column=j, padx=8, pady=8, sticky="nsew")
# # # # #                 btn_frame = tk.Frame(btn_outer, bg="#0f1419", relief=tk.RAISED, bd=3)
# # # # #                 btn_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
# # # # #                 btn = tk.Button(btn_frame, font=("Arial", 9, "bold"),
# # # # #                                 relief=tk.FLAT, bd=0, state=tk.DISABLED,
# # # # #                                 cursor="hand2", fg="white",
# # # # #                                 activeforeground="white",
# # # # #                                 command=lambda p=1, index=idx: self.on_color_click(p, index))
# # # # #                 btn.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
# # # # #                 self.player1_buttons.append(btn)

# # # # #         # CENTER AREA
# # # # #         center_container = tk.Frame(game_frame, bg="#0a0e27")
# # # # #         center_container.grid(row=0, column=1, sticky="nsew", padx=10, pady=5)

# # # # #         vs_outer = tk.Frame(center_container, bg="#ff3366", relief=tk.RAISED, bd=3)
# # # # #         vs_outer.pack(pady=10)
# # # # #         vs_inner = tk.Frame(vs_outer, bg="#0a0e27")
# # # # #         vs_inner.pack(padx=3, pady=3)
# # # # #         self.vs_label = tk.Label(vs_inner, text="⚔ VS ⚔", font=("Arial", 28, "bold"),
# # # # #                                  bg="#0a0e27", fg="#00f5ff")
# # # # #         self.vs_label.pack(padx=15, pady=8)

# # # # #         display_container = tk.Frame(center_container, bg="#0a0e27")
# # # # #         display_container.pack(expand=True, fill=tk.BOTH, pady=15)
# # # # #         display_outer1 = tk.Frame(display_container, bg="#00f5ff", relief=tk.RAISED, bd=4)
# # # # #         display_outer1.pack(expand=True, fill=tk.BOTH)
# # # # #         display_outer2 = tk.Frame(display_outer1, bg="#1a1f3a", relief=tk.RIDGE, bd=3)
# # # # #         display_outer2.pack(expand=True, fill=tk.BOTH, padx=3, pady=3)
# # # # #         display_inner = tk.Frame(display_outer2, bg="#0f1419", relief=tk.SUNKEN, bd=4)
# # # # #         display_inner.pack(expand=True, fill=tk.BOTH, padx=3, pady=3)

# # # # #         self.color_display = tk.Label(display_inner, text="PRESS\nSTART\nTO PLAY",
# # # # #                                       font=("Arial", 18, "bold"),
# # # # #                                       bg="#0a0e27", fg="#00f5ff")
# # # # #         self.color_display.pack(expand=True, fill=tk.BOTH, padx=8, pady=8)

# # # # #         btn_container = tk.Frame(center_container, bg="#0a0e27")
# # # # #         btn_container.pack(pady=10)

# # # # #         start_outer = tk.Frame(btn_container, bg="#00ff88", relief=tk.RAISED, bd=3)
# # # # #         start_outer.pack(pady=8)
# # # # #         self.start_button = tk.Button(start_outer, text="▶ START GAME",
# # # # #                                       font=("Arial", 16, "bold"),
# # # # #                                       command=self.start_game, bg="#00cc6a", fg="white",
# # # # #                                       activebackground="#00ff88", activeforeground="white",
# # # # #                                       relief=tk.FLAT, bd=0, cursor="hand2")
# # # # #         self.start_button.pack(padx=2, pady=2, ipadx=20, ipady=10)

# # # # #         restart_outer = tk.Frame(btn_container, bg="#ff6b35", relief=tk.RAISED, bd=3)
# # # # #         restart_outer.pack(pady=8)
# # # # #         self.restart_button = tk.Button(restart_outer, text="↻ RESTART",
# # # # #                                         font=("Arial", 16, "bold"),
# # # # #                                         command=self.restart_game, bg="#e64a19", fg="white",
# # # # #                                         activebackground="#ff6b35", activeforeground="white",
# # # # #                                         relief=tk.FLAT, bd=0, cursor="hand2")
# # # # #         self.restart_button.pack(padx=2, pady=2, ipadx=20, ipady=10)

# # # # #         # PLAYER 2 (RoboArm)
# # # # #         p2_container = tk.Frame(game_frame, bg="#0a0e27")
# # # # #         p2_container.grid(row=0, column=2, sticky="nsew", padx=10, pady=5)

# # # # #         p2_outer = tk.Frame(p2_container, bg="#00b8ff", relief=tk.RAISED, bd=0)
# # # # #         p2_outer.pack(fill=tk.X, pady=(0, 10))

# # # # #         p2_header = tk.Frame(p2_outer, bg="#0091ea")
# # # # #         p2_header.pack(fill=tk.BOTH, padx=3, pady=3)

# # # # #         p2_label_frame = tk.Frame(p2_header, bg="#0091ea")
# # # # #         p2_label_frame.pack(expand=True, pady=10)

# # # # #         p2_title = tk.Label(p2_label_frame, text="ROBOARM",
# # # # #                             font=("Arial", 24, "bold"), bg="#0091ea", fg="white")
# # # # #         p2_title.pack()

# # # # #         p2_score_frame = tk.Frame(p2_label_frame, bg="#00b8ff", relief=tk.RAISED, bd=3)
# # # # #         p2_score_frame.pack(pady=5)

# # # # #         tk.Label(p2_score_frame, text="SCORE", font=("Arial", 9, "bold"),
# # # # #                  bg="#00b8ff", fg="white").pack()
# # # # #         self.p2_score_display = tk.Label(p2_score_frame, textvariable=self.player2_score,
# # # # #                                          font=("Arial", 32, "bold"), bg="#00b8ff",
# # # # #                                          fg="#FFD700", width=3)
# # # # #         self.p2_score_display.pack(padx=15, pady=5)

# # # # #         # Player 2 grid
# # # # #         grid2_outer = tk.Frame(p2_container, bg="#1a1f3a", relief=tk.RIDGE, bd=4)
# # # # #         grid2_outer.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)
# # # # #         grid2_frame = tk.Frame(grid2_outer, bg="#0a0e27")
# # # # #         grid2_frame.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)
# # # # #         for i in range(2):
# # # # #             grid2_frame.grid_rowconfigure(i, weight=1)
# # # # #         for j in range(3):
# # # # #             grid2_frame.grid_columnconfigure(j, weight=1)
# # # # #         for i in range(2):
# # # # #             for j in range(3):
# # # # #                 idx = i*3+j
# # # # #                 btn_outer = tk.Frame(grid2_frame, bg="#1a1f3a", relief=tk.RIDGE, bd=2)
# # # # #                 btn_outer.grid(row=i, column=j, padx=8, pady=8, sticky="nsew")
# # # # #                 btn_frame = tk.Frame(btn_outer, bg="#0f1419", relief=tk.RAISED, bd=3)
# # # # #                 btn_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
# # # # #                 btn = tk.Button(btn_frame, font=("Arial", 9, "bold"),
# # # # #                                 relief=tk.FLAT, bd=0, state=tk.DISABLED,
# # # # #                                 cursor="hand2", fg="white",
# # # # #                                 activeforeground="white",
# # # # #                                 command=lambda p=2, index=idx: self.on_color_click(p, index))
# # # # #                 btn.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
# # # # #                 self.player2_buttons.append(btn)

# # # # #         footer = tk.Frame(main_frame, bg="#1a1f3a")
# # # # #         footer.pack(fill=tk.X, side=tk.BOTTOM)
# # # # #         tk.Label(footer, text="Lift the cube to select your color • First to match wins the point!",
# # # # #                  font=("Arial", 10), bg="#1a1f3a", fg="#00f5ff").pack(pady=10)

# # # # #     def animate_title(self):
# # # # #         colors = ["#00f5ff", "#ff3366", "#00ff88", "#ffe500"]
# # # # #         self.title_label.config(fg=colors[self.pulse_state % len(colors)])
# # # # #         self.pulse_state += 1
# # # # #         self.root.after(800, self.animate_title)

# # # # #     def initialize_grids(self):
# # # # #         indices = list(range(6))
# # # # #         self.player1_colors = random.sample(indices, 6)
# # # # #         self.player2_colors = random.sample(indices, 6)
# # # # #         for i, btn in enumerate(self.player1_buttons):
# # # # #             color_idx = self.player1_colors[i]
# # # # #             btn.config(bg=self.colors[color_idx],
# # # # #                        activebackground=self.colors[color_idx],
# # # # #                        text=f"GPIO\n{self.player1_limit_switches[i]}", state=tk.DISABLED)
# # # # #         for i, btn in enumerate(self.player2_buttons):
# # # # #             color_idx = self.player2_colors[i]
# # # # #             btn.config(bg=self.colors[color_idx],
# # # # #                        activebackground=self.colors[color_idx],
# # # # #                        text=f"GPIO\n{self.player2_limit_switches[i]}", state=tk.DISABLED)

# # # # #     def start_game(self):
# # # # #         self.start_button.config(state=tk.DISABLED)
# # # # #         self.start_button.master.config(bg="#555555")
# # # # #         self.game_active = True
# # # # #         self.color_sequence = random.sample(list(range(6)), 6)
# # # # #         self.current_index = 0
# # # # #         self.enable_grids()
# # # # #         self.show_current_color()
# # # # #         self.flash_display()

# # # # #     def flash_display(self, count=0):
# # # # #         if count < 3:
# # # # #             current_bg = self.color_display['bg']
# # # # #             self.color_display.config(bg="#ffffff" if current_bg != "#ffffff" else "#0a0e27")
# # # # #             self.root.after(100, lambda: self.flash_display(count + 1))
# # # # #         else:
# # # # #             self.show_current_color()

# # # # #     def show_current_color(self):
# # # # #         if self.current_index < len(self.color_sequence):
# # # # #             color_idx = self.color_sequence[self.current_index]
# # # # #             current_color = self.colors[color_idx]
# # # # #             color_name = self.color_names[color_idx]
# # # # #             self.color_display.config(bg=current_color, text=color_name, fg="white",
# # # # #                                       font=("Arial", 24, "bold"))
# # # # #         else:
# # # # #             self.end_game()

# # # # #     def enable_grids(self):
# # # # #         for btn in self.player1_buttons + self.player2_buttons:
# # # # #             btn.config(state=tk.NORMAL)

# # # # #     def disable_grids(self):
# # # # #         for btn in self.player1_buttons + self.player2_buttons:
# # # # #             btn.config(state=tk.DISABLED)

# # # # #     def on_color_click(self, player, button_index):
# # # # #         if not self.game_active:
# # # # #             return
# # # # #         current_color_idx = self.color_sequence[self.current_index]
# # # # #         clicked_idx = self.player1_colors[button_index] if player == 1 else self.player2_colors[button_index]
# # # # #         if clicked_idx == current_color_idx:
# # # # #             if player == 1:
# # # # #                 self.player1_score.set(self.player1_score.get() + 1)
# # # # #                 self.animate_score(self.p1_score_display)
# # # # #             else:
# # # # #                 self.player2_score.set(self.player2_score.get() + 1)
# # # # #                 self.animate_score(self.p2_score_display)
# # # # #             self.disable_grids()
# # # # #             self.remove_color_from_grids(current_color_idx)
# # # # #             self.root.after(600, self.next_color)

# # # # #     def animate_score(self, label, count=0):
# # # # #         if count < 4:
# # # # #             scale = 1.2 if count % 2 == 0 else 1.0
# # # # #             size = int(32 * scale)
# # # # #             label.config(font=("Arial", size, "bold"))
# # # # #             self.root.after(100, lambda: self.animate_score(label, count + 1))

# # # # #     def remove_color_from_grids(self, color_idx):
# # # # #         for i, btn_color_idx in enumerate(self.player1_colors):
# # # # #             if btn_color_idx == color_idx:
# # # # #                 self.player1_buttons[i].config(bg='#1a1f3a', text="✓", fg="#00ff88", state=tk.DISABLED)
# # # # #         for i, btn_color_idx in enumerate(self.player2_colors):
# # # # #             if btn_color_idx == color_idx:
# # # # #                 self.player2_buttons[i].config(bg='#1a1f3a', text="✓", fg="#00ff88", state=tk.DISABLED)

# # # # #     def next_color(self):
# # # # #         self.current_index += 1
# # # # #         if self.current_index < len(self.color_sequence):
# # # # #             self.show_current_color()
# # # # #             self.enable_grids()
# # # # #         else:
# # # # #             self.end_game()

# # # # #     # --- NEW END GAME SECTION ---
# # # # #     def end_game(self):
# # # # #         self.game_active = False
# # # # #         self.disable_grids()

# # # # #         p1 = self.player1_score.get()
# # # # #         p2 = self.player2_score.get()
# # # # #         if p1 > p2:
# # # # #             winner_text = "⚙️ HUMAN WINS!"
# # # # #             winner_color = "#00b8ff"
# # # # #             bg_start = "#0a1d27"
# # # # #             bg_target = "#030033"
# # # # #         elif p2 > p1:
# # # # #             winner_text = "🤖 ROBOARM WINS!"
# # # # #             winner_color = "#ff0037"
# # # # #             bg_start = "#270a0e"
# # # # #             bg_target = "#590015"
# # # # #         else:
# # # # #             winner_text = "🤝 DRAW!"
# # # # #             winner_color = "#ffd700"
# # # # #             bg_start = "#0a0e27"
# # # # #             bg_target = "#333300"

# # # # #         overlay = tk.Frame(self.root, bg=bg_start)
# # # # #         overlay.place(relx=0, rely=0, relwidth=1, relheight=1)

# # # # #         winner_label = tk.Label(
# # # # #             overlay, text=winner_text, font=("Arial", 60, "bold"),
# # # # #             fg=winner_color, bg=bg_start
# # # # #         )
# # # # #         winner_label.pack(expand=True)

# # # # #         score_text = f"FINAL SCORE\nHUMAN: {p1}   |   ROBOARM: {p2}"
# # # # #         score_label = tk.Label(
# # # # #             overlay, text=score_text, font=("Arial", 22, "bold"),
# # # # #             fg="#00f5ff", bg=bg_start
# # # # #         )
# # # # #         score_label.pack()

# # # # #         restart_button = tk.Button(
# # # # #             overlay, text="↻ PLAY AGAIN", font=("Arial", 20, "bold"),
# # # # #             bg=winner_color, fg="white", activebackground=winner_color,
# # # # #             activeforeground="white", relief=tk.FLAT, bd=0, cursor="hand2",
# # # # #             command=lambda: self._reset_after_game(overlay)
# # # # #         )
# # # # #         restart_button.pack(pady=30, ipadx=20, ipady=10)

# # # # #         self.animate_glow(winner_label, winner_color)
# # # # #         self.fade_background(overlay, bg_start, bg_target, 0)

# # # # #     def animate_glow(self, label, color, step=0):
# # # # #         glow_levels = [0.7, 0.85, 1.0, 0.85, 0.7]
# # # # #         idx = step % len(glow_levels)
# # # # #         scale = glow_levels[idx]
# # # # #         r, g, b = self.hex_to_rgb(color)
# # # # #         glow_color = f'#{int(r * scale):02x}{int(g * scale):02x}{int(b * scale):02x}'
# # # # #         label.config(fg=glow_color)
# # # # #         self.root.after(150, lambda: self.animate_glow(label, color, step + 1))

# # # # #     def fade_background(self, frame, start_color, end_color, step):
# # # # #         steps = 20
# # # # #         if step <= steps:
# # # # #             start_rgb = self.hex_to_rgb(start_color)
# # # # #             end_rgb = self.hex_to_rgb(end_color)
# # # # #             r = int(start_rgb[0] + (end_rgb[0] - start_rgb[0]) * step / steps)
# # # # #             g = int(start_rgb[1] + (end_rgb[1] - start_rgb[1]) * step / steps)
# # # # #             b = int(start_rgb[2] + (end_rgb[2] - start_rgb[2]) * step / steps)
# # # # #             frame.config(bg=f'#{r:02x}{g:02x}{b:02x}')
# # # # #             for widget in frame.winfo_children():
# # # # #                 widget.config(bg=f'#{r:02x}{g:02x}{b:02x}')
# # # # #             self.root.after(50, lambda: self.fade_background(frame, start_color, end_color, step + 1))

# # # # #     def hex_to_rgb(self, hex_color):
# # # # #         hex_color = hex_color.lstrip('#')
# # # # #         return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

# # # # #     def _reset_after_game(self, overlay):
# # # # #         overlay.destroy()
# # # # #         self.restart_game()

# # # # #     def restart_game(self):
# # # # #         self.player1_score.set(0)
# # # # #         self.player2_score.set(0)
# # # # #         self.initialize_grids()
# # # # #         self.start_button.config(state=tk.NORMAL)
# # # # #         self.start_button.master.config(bg="#00cc6a")
# # # # #         self.color_display.config(bg="#0a0e27", text="PRESS\nSTART\nTO PLAY", fg="#00f5ff")

# # # # # if __name__ == "__main__":
# # # # #     root = tk.Tk()
# # # # #     app = ColorMatchGame(root)
# # # # #     root.mainloop()






# # # # import tkinter as tk
# # # # import random

# # # # class ColorMatchGame:
# # # #     def __init__(self, root):
# # # #         self.root = root
# # # #         self.root.title("⚡ Color Match Arena ⚡")

# # # #         # Get screen dimensions
# # # #         screen_width = self.root.winfo_screenwidth()
# # # #         screen_height = self.root.winfo_screenheight()

# # # #         # Set window to 90% of screen size with minimum constraints
# # # #         window_width = max(1200, int(screen_width * 0.9))
# # # #         window_height = max(800, int(screen_height * 0.9))

# # # #         # Center the window
# # # #         x = (screen_width - window_width) // 2
# # # #         y = (screen_height - window_height) // 2

# # # #         self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
# # # #         self.root.configure(bg="#0a0e27")
# # # #         self.root.minsize(1000, 700)

# # # #         # Define colors
# # # #         self.colors = ["#FF3366", "#00F5FF", "#00FF88", "#FFE500", "#B84EFF", "#FF6B35"]
# # # #         self.color_names = ["RED", "CYAN", "GREEN", "YELLOW", "PURPLE", "ORANGE"]

# # # #         # Game state
# # # #         self.player1_score = tk.IntVar(value=0)
# # # #         self.player2_score = tk.IntVar(value=0)
# # # #         self.color_sequence = []
# # # #         self.current_index = 0
# # # #         self.game_active = False
# # # #         self.pulse_state = 0

# # # #         self.player1_buttons = []
# # # #         self.player2_buttons = []
# # # #         self.player1_colors = []
# # # #         self.player2_colors = []

# # # #         # Limit switch GPIO pin assignments
# # # #         # These switches are NORMALLY PRESSED by cubes sitting on them
# # # #         # When a player LIFTS a cube, the switch RELEASES (RISING edge)
# # # #         self.player1_limit_switches = [17, 27, 22, 23, 24, 25]
# # # #         self.player2_limit_switches = [5, 6, 13, 19, 26, 21]

# # # #         # Initialize GPIO (uncomment when using real hardware)
# # # #         # self.setup_gpio()

# # # #         self.create_widgets()
# # # #         self.initialize_grids()
# # # #         self.animate_title()

# # # #         self.root.bind('<Configure>', self.on_window_resize)

# # # #     def setup_gpio(self):
# # # #         """
# # # #         Setup GPIO pins for limit switches.
# # # #         IMPORTANT: Limit switches are NORMALLY PRESSED by cubes.
# # # #         When a player LIFTS the cube, the switch RELEASES and triggers the action.
        
# # # #         Uncomment this method and call it in __init__ when using real Raspberry Pi hardware.
# # # #         """
# # # #         # import RPi.GPIO as GPIO
# # # #         # 
# # # #         # GPIO.setmode(GPIO.BCM)
# # # #         # GPIO.setwarnings(False)
# # # #         # 
# # # #         # # Setup Player 1 (Human) limit switches
# # # #         # # Using PULL_DOWN because switches are normally pressed (closed circuit)
# # # #         # for i, pin in enumerate(self.player1_limit_switches):
# # # #         #     GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
# # # #         #     # RISING edge = switch released (cube lifted)
# # # #         #     # We need to capture the index properly in the callback
# # # #         #     GPIO.add_event_detect(
# # # #         #         pin, 
# # # #         #         GPIO.RISING, 
# # # #         #         callback=lambda channel, idx=i: self.on_limit_switch_released(1, idx),
# # # #         #         bouncetime=200  # 200ms debounce to prevent false triggers
# # # #         #     )
# # # #         # 
# # # #         # # Setup Player 2 (RoboArm) limit switches
# # # #         # for i, pin in enumerate(self.player2_limit_switches):
# # # #         #     GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
# # # #         #     # RISING edge = switch released (cube lifted)
# # # #         #     GPIO.add_event_detect(
# # # #         #         pin,
# # # #         #         GPIO.RISING,
# # # #         #         callback=lambda channel, idx=i: self.on_limit_switch_released(2, idx),
# # # #         #         bouncetime=200
# # # #         #     )
# # # #         pass

# # # #     def on_limit_switch_released(self, player, button_index):
# # # #         """
# # # #         Called when a physical limit switch is RELEASED (cube lifted).
# # # #         This triggers the same response as clicking the button in the GUI.
        
# # # #         Args:
# # # #             player: 1 for Human, 2 for RoboArm
# # # #             button_index: Index of the button (0-5)
# # # #         """
# # # #         # Use after_idle to ensure thread safety when calling from GPIO callback
# # # #         self.root.after_idle(lambda: self.on_color_click(player, button_index))

# # # #     def on_window_resize(self, event):
# # # #         if event.widget == self.root:
# # # #             width = self.root.winfo_width()
# # # #             scale = max(0.7, min(1.2, width / 1400))
# # # #             title_size = int(42 * scale)
# # # #             self.title_label.config(font=("Arial", title_size, "bold"))

# # # #     def create_widgets(self):
# # # #         main_frame = tk.Frame(self.root, bg="#0a0e27")
# # # #         main_frame.pack(fill=tk.BOTH, expand=True)

# # # #         # Header
# # # #         header_frame = tk.Frame(main_frame, bg="#1a1f3a")
# # # #         header_frame.pack(fill=tk.X, pady=(0, 5))

# # # #         title_container = tk.Frame(header_frame, bg="#1a1f3a")
# # # #         title_container.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

# # # #         self.title_label = tk.Label(title_container, text="COLOR MATCH ARENA",
# # # #                                     font=("Arial", 42, "bold"),
# # # #                                     bg="#1a1f3a", fg="#00f5ff")
# # # #         self.title_label.pack(pady=15)

# # # #         subtitle = tk.Label(title_container, text="⚡ SPEED • ACCURACY • VICTORY ⚡",
# # # #                             font=("Arial", 12), bg="#1a1f3a", fg="#ff3366")
# # # #         subtitle.pack(pady=(0, 10))

# # # #         # Game area
# # # #         game_frame = tk.Frame(main_frame, bg="#0a0e27")
# # # #         game_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)

# # # #         game_frame.grid_columnconfigure(0, weight=2)
# # # #         game_frame.grid_columnconfigure(1, weight=1)
# # # #         game_frame.grid_columnconfigure(2, weight=2)
# # # #         game_frame.grid_rowconfigure(0, weight=1)

# # # #         # PLAYER 1 (Human)
# # # #         p1_container = tk.Frame(game_frame, bg="#0a0e27")
# # # #         p1_container.grid(row=0, column=0, sticky="nsew", padx=10, pady=5)

# # # #         p1_outer = tk.Frame(p1_container, bg="#ff1744", relief=tk.RAISED, bd=0)
# # # #         p1_outer.pack(fill=tk.X, pady=(0, 10))

# # # #         p1_header = tk.Frame(p1_outer, bg="#d50000")
# # # #         p1_header.pack(fill=tk.BOTH, padx=3, pady=3)

# # # #         p1_label_frame = tk.Frame(p1_header, bg="#d50000")
# # # #         p1_label_frame.pack(expand=True, pady=10)

# # # #         p1_title = tk.Label(p1_label_frame, text="HUMAN",
# # # #                             font=("Arial", 24, "bold"), bg="#d50000", fg="white")
# # # #         p1_title.pack()

# # # #         p1_score_frame = tk.Frame(p1_label_frame, bg="#ff1744", relief=tk.RAISED, bd=3)
# # # #         p1_score_frame.pack(pady=5)

# # # #         tk.Label(p1_score_frame, text="SCORE", font=("Arial", 9, "bold"),
# # # #                  bg="#ff1744", fg="white").pack()
# # # #         self.p1_score_display = tk.Label(p1_score_frame, textvariable=self.player1_score,
# # # #                                          font=("Arial", 32, "bold"), bg="#ff1744",
# # # #                                          fg="#FFD700", width=3)
# # # #         self.p1_score_display.pack(padx=15, pady=5)

# # # #         # Player 1 grid
# # # #         grid1_outer = tk.Frame(p1_container, bg="#1a1f3a", relief=tk.RIDGE, bd=4)
# # # #         grid1_outer.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)

# # # #         grid1_frame = tk.Frame(grid1_outer, bg="#0a0e27")
# # # #         grid1_frame.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)

# # # #         for i in range(2):
# # # #             grid1_frame.grid_rowconfigure(i, weight=1)
# # # #         for j in range(3):
# # # #             grid1_frame.grid_columnconfigure(j, weight=1)

# # # #         for i in range(2):
# # # #             for j in range(3):
# # # #                 idx = i*3+j
# # # #                 btn_outer = tk.Frame(grid1_frame, bg="#1a1f3a", relief=tk.RIDGE, bd=2)
# # # #                 btn_outer.grid(row=i, column=j, padx=8, pady=8, sticky="nsew")
# # # #                 btn_frame = tk.Frame(btn_outer, bg="#0f1419", relief=tk.RAISED, bd=3)
# # # #                 btn_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
# # # #                 btn = tk.Button(btn_frame, font=("Arial", 9, "bold"),
# # # #                                 relief=tk.FLAT, bd=0, state=tk.DISABLED,
# # # #                                 cursor="hand2", fg="white",
# # # #                                 activeforeground="white",
# # # #                                 command=lambda p=1, index=idx: self.on_color_click(p, index))
# # # #                 btn.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
# # # #                 self.player1_buttons.append(btn)

# # # #         # CENTER AREA
# # # #         center_container = tk.Frame(game_frame, bg="#0a0e27")
# # # #         center_container.grid(row=0, column=1, sticky="nsew", padx=10, pady=5)

# # # #         vs_outer = tk.Frame(center_container, bg="#ff3366", relief=tk.RAISED, bd=3)
# # # #         vs_outer.pack(pady=10)
# # # #         vs_inner = tk.Frame(vs_outer, bg="#0a0e27")
# # # #         vs_inner.pack(padx=3, pady=3)
# # # #         self.vs_label = tk.Label(vs_inner, text="⚔ VS ⚔", font=("Arial", 28, "bold"),
# # # #                                  bg="#0a0e27", fg="#00f5ff")
# # # #         self.vs_label.pack(padx=15, pady=8)

# # # #         display_container = tk.Frame(center_container, bg="#0a0e27")
# # # #         display_container.pack(expand=True, fill=tk.BOTH, pady=15)
# # # #         display_outer1 = tk.Frame(display_container, bg="#00f5ff", relief=tk.RAISED, bd=4)
# # # #         display_outer1.pack(expand=True, fill=tk.BOTH)
# # # #         display_outer2 = tk.Frame(display_outer1, bg="#1a1f3a", relief=tk.RIDGE, bd=3)
# # # #         display_outer2.pack(expand=True, fill=tk.BOTH, padx=3, pady=3)
# # # #         display_inner = tk.Frame(display_outer2, bg="#0f1419", relief=tk.SUNKEN, bd=4)
# # # #         display_inner.pack(expand=True, fill=tk.BOTH, padx=3, pady=3)

# # # #         self.color_display = tk.Label(display_inner, text="PRESS\nSTART\nTO PLAY",
# # # #                                       font=("Arial", 18, "bold"),
# # # #                                       bg="#0a0e27", fg="#00f5ff")
# # # #         self.color_display.pack(expand=True, fill=tk.BOTH, padx=8, pady=8)

# # # #         btn_container = tk.Frame(center_container, bg="#0a0e27")
# # # #         btn_container.pack(pady=10)

# # # #         start_outer = tk.Frame(btn_container, bg="#00ff88", relief=tk.RAISED, bd=3)
# # # #         start_outer.pack(pady=8)
# # # #         self.start_button = tk.Button(start_outer, text="▶ START GAME",
# # # #                                       font=("Arial", 16, "bold"),
# # # #                                       command=self.start_game, bg="#00cc6a", fg="white",
# # # #                                       activebackground="#00ff88", activeforeground="white",
# # # #                                       relief=tk.FLAT, bd=0, cursor="hand2")
# # # #         self.start_button.pack(padx=2, pady=2, ipadx=20, ipady=10)

# # # #         restart_outer = tk.Frame(btn_container, bg="#ff6b35", relief=tk.RAISED, bd=3)
# # # #         restart_outer.pack(pady=8)
# # # #         self.restart_button = tk.Button(restart_outer, text="↻ RESTART",
# # # #                                         font=("Arial", 16, "bold"),
# # # #                                         command=self.restart_game, bg="#e64a19", fg="white",
# # # #                                         activebackground="#ff6b35", activeforeground="white",
# # # #                                         relief=tk.FLAT, bd=0, cursor="hand2")
# # # #         self.restart_button.pack(padx=2, pady=2, ipadx=20, ipady=10)

# # # #         # PLAYER 2 (RoboArm)
# # # #         p2_container = tk.Frame(game_frame, bg="#0a0e27")
# # # #         p2_container.grid(row=0, column=2, sticky="nsew", padx=10, pady=5)

# # # #         p2_outer = tk.Frame(p2_container, bg="#00b8ff", relief=tk.RAISED, bd=0)
# # # #         p2_outer.pack(fill=tk.X, pady=(0, 10))

# # # #         p2_header = tk.Frame(p2_outer, bg="#0091ea")
# # # #         p2_header.pack(fill=tk.BOTH, padx=3, pady=3)

# # # #         p2_label_frame = tk.Frame(p2_header, bg="#0091ea")
# # # #         p2_label_frame.pack(expand=True, pady=10)

# # # #         p2_title = tk.Label(p2_label_frame, text="ROBOARM",
# # # #                             font=("Arial", 24, "bold"), bg="#0091ea", fg="white")
# # # #         p2_title.pack()

# # # #         p2_score_frame = tk.Frame(p2_label_frame, bg="#00b8ff", relief=tk.RAISED, bd=3)
# # # #         p2_score_frame.pack(pady=5)

# # # #         tk.Label(p2_score_frame, text="SCORE", font=("Arial", 9, "bold"),
# # # #                  bg="#00b8ff", fg="white").pack()
# # # #         self.p2_score_display = tk.Label(p2_score_frame, textvariable=self.player2_score,
# # # #                                          font=("Arial", 32, "bold"), bg="#00b8ff",
# # # #                                          fg="#FFD700", width=3)
# # # #         self.p2_score_display.pack(padx=15, pady=5)

# # # #         # Player 2 grid
# # # #         grid2_outer = tk.Frame(p2_container, bg="#1a1f3a", relief=tk.RIDGE, bd=4)
# # # #         grid2_outer.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)
# # # #         grid2_frame = tk.Frame(grid2_outer, bg="#0a0e27")
# # # #         grid2_frame.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)
# # # #         for i in range(2):
# # # #             grid2_frame.grid_rowconfigure(i, weight=1)
# # # #         for j in range(3):
# # # #             grid2_frame.grid_columnconfigure(j, weight=1)
# # # #         for i in range(2):
# # # #             for j in range(3):
# # # #                 idx = i*3+j
# # # #                 btn_outer = tk.Frame(grid2_frame, bg="#1a1f3a", relief=tk.RIDGE, bd=2)
# # # #                 btn_outer.grid(row=i, column=j, padx=8, pady=8, sticky="nsew")
# # # #                 btn_frame = tk.Frame(btn_outer, bg="#0f1419", relief=tk.RAISED, bd=3)
# # # #                 btn_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
# # # #                 btn = tk.Button(btn_frame, font=("Arial", 9, "bold"),
# # # #                                 relief=tk.FLAT, bd=0, state=tk.DISABLED,
# # # #                                 cursor="hand2", fg="white",
# # # #                                 activeforeground="white",
# # # #                                 command=lambda p=2, index=idx: self.on_color_click(p, index))
# # # #                 btn.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
# # # #                 self.player2_buttons.append(btn)

# # # #         footer = tk.Frame(main_frame, bg="#1a1f3a")
# # # #         footer.pack(fill=tk.X, side=tk.BOTTOM)
# # # #         tk.Label(footer, text="Lift the cube to select your color • First to match wins the point!",
# # # #                  font=("Arial", 10), bg="#1a1f3a", fg="#00f5ff").pack(pady=10)

# # # #     def animate_title(self):
# # # #         colors = ["#00f5ff", "#ff3366", "#00ff88", "#ffe500"]
# # # #         self.title_label.config(fg=colors[self.pulse_state % len(colors)])
# # # #         self.pulse_state += 1
# # # #         self.root.after(800, self.animate_title)

# # # #     def initialize_grids(self):
# # # #         indices = list(range(6))
# # # #         self.player1_colors = random.sample(indices, 6)
# # # #         self.player2_colors = random.sample(indices, 6)
# # # #         for i, btn in enumerate(self.player1_buttons):
# # # #             color_idx = self.player1_colors[i]
# # # #             btn.config(bg=self.colors[color_idx],
# # # #                        activebackground=self.colors[color_idx],
# # # #                        text=f"GPIO\n{self.player1_limit_switches[i]}", state=tk.DISABLED)
# # # #         for i, btn in enumerate(self.player2_buttons):
# # # #             color_idx = self.player2_colors[i]
# # # #             btn.config(bg=self.colors[color_idx],
# # # #                        activebackground=self.colors[color_idx],
# # # #                        text=f"GPIO\n{self.player2_limit_switches[i]}", state=tk.DISABLED)

# # # #     def start_game(self):
# # # #         self.start_button.config(state=tk.DISABLED)
# # # #         self.start_button.master.config(bg="#555555")
# # # #         self.game_active = True
# # # #         self.color_sequence = random.sample(list(range(6)), 6)
# # # #         self.current_index = 0
# # # #         self.enable_grids()
# # # #         self.show_current_color()
# # # #         self.flash_display()

# # # #     def flash_display(self, count=0):
# # # #         if count < 3:
# # # #             current_bg = self.color_display['bg']
# # # #             self.color_display.config(bg="#ffffff" if current_bg != "#ffffff" else "#0a0e27")
# # # #             self.root.after(100, lambda: self.flash_display(count + 1))
# # # #         else:
# # # #             self.show_current_color()

# # # #     def show_current_color(self):
# # # #         if self.current_index < len(self.color_sequence):
# # # #             color_idx = self.color_sequence[self.current_index]
# # # #             current_color = self.colors[color_idx]
# # # #             color_name = self.color_names[color_idx]
# # # #             self.color_display.config(bg=current_color, text=color_name, fg="white",
# # # #                                       font=("Arial", 24, "bold"))
# # # #         else:
# # # #             self.end_game()

# # # #     def enable_grids(self):
# # # #         for btn in self.player1_buttons + self.player2_buttons:
# # # #             if btn['text'].startswith('GPIO'):  # Only enable buttons that haven't been used
# # # #                 btn.config(state=tk.NORMAL)

# # # #     def disable_grids(self):
# # # #         for btn in self.player1_buttons + self.player2_buttons:
# # # #             btn.config(state=tk.DISABLED)

# # # #     def on_color_click(self, player, button_index):
# # # #         if not self.game_active:
# # # #             return
# # # #         current_color_idx = self.color_sequence[self.current_index]
# # # #         clicked_idx = self.player1_colors[button_index] if player == 1 else self.player2_colors[button_index]
# # # #         if clicked_idx == current_color_idx:
# # # #             if player == 1:
# # # #                 self.player1_score.set(self.player1_score.get() + 1)
# # # #                 self.animate_score(self.p1_score_display)
# # # #             else:
# # # #                 self.player2_score.set(self.player2_score.get() + 1)
# # # #                 self.animate_score(self.p2_score_display)
# # # #             self.disable_grids()
# # # #             self.remove_color_from_grids(current_color_idx)
# # # #             self.root.after(600, self.next_color)

# # # #     def animate_score(self, label, count=0):
# # # #         if count < 4:
# # # #             scale = 1.2 if count % 2 == 0 else 1.0
# # # #             size = int(32 * scale)
# # # #             label.config(font=("Arial", size, "bold"))
# # # #             self.root.after(100, lambda: self.animate_score(label, count + 1))

# # # #     def remove_color_from_grids(self, color_idx):
# # # #         for i, btn_color_idx in enumerate(self.player1_colors):
# # # #             if btn_color_idx == color_idx:
# # # #                 self.player1_buttons[i].config(bg='#1a1f3a', text="✓", fg="#00ff88", 
# # # #                                               state=tk.DISABLED, activebackground='#1a1f3a')
# # # #         for i, btn_color_idx in enumerate(self.player2_colors):
# # # #             if btn_color_idx == color_idx:
# # # #                 self.player2_buttons[i].config(bg='#1a1f3a', text="✓", fg="#00ff88", 
# # # #                                               state=tk.DISABLED, activebackground='#1a1f3a')

# # # #     def next_color(self):
# # # #         self.current_index += 1
# # # #         if self.current_index < len(self.color_sequence):
# # # #             self.show_current_color()
# # # #             self.enable_grids()
# # # #         else:
# # # #             self.end_game()

# # # #     def end_game(self):
# # # #         self.game_active = False
# # # #         self.disable_grids()

# # # #         p1 = self.player1_score.get()
# # # #         p2 = self.player2_score.get()
# # # #         if p1 > p2:
# # # #             winner_text = "⚙️ HUMAN WINS!"
# # # #             winner_color = "#00b8ff"
# # # #             bg_start = "#0a1d27"
# # # #             bg_target = "#030033"
# # # #         elif p2 > p1:
# # # #             winner_text = "🤖 ROBOARM WINS!"
# # # #             winner_color = "#ff0037"
# # # #             bg_start = "#270a0e"
# # # #             bg_target = "#590015"
# # # #         else:
# # # #             winner_text = "🤝 DRAW!"
# # # #             winner_color = "#ffd700"
# # # #             bg_start = "#0a0e27"
# # # #             bg_target = "#333300"

# # # #         overlay = tk.Frame(self.root, bg=bg_start)
# # # #         overlay.place(relx=0, rely=0, relwidth=1, relheight=1)

# # # #         winner_label = tk.Label(
# # # #             overlay, text=winner_text, font=("Arial", 60, "bold"),
# # # #             fg=winner_color, bg=bg_start
# # # #         )
# # # #         winner_label.pack(expand=True)

# # # #         score_text = f"FINAL SCORE\nHUMAN: {p1}   |   ROBOARM: {p2}"
# # # #         score_label = tk.Label(
# # # #             overlay, text=score_text, font=("Arial", 22, "bold"),
# # # #             fg="#00f5ff", bg=bg_start
# # # #         )
# # # #         score_label.pack()

# # # #         restart_button = tk.Button(
# # # #             overlay, text="↻ PLAY AGAIN", font=("Arial", 20, "bold"),
# # # #             bg=winner_color, fg="white", activebackground=winner_color,
# # # #             activeforeground="white", relief=tk.FLAT, bd=0, cursor="hand2",
# # # #             command=lambda: self._reset_after_game(overlay)
# # # #         )
# # # #         restart_button.pack(pady=30, ipadx=20, ipady=10)

# # # #         self.animate_glow(winner_label, winner_color)
# # # #         self.fade_background(overlay, bg_start, bg_target, 0)

# # # #     def animate_glow(self, label, color, step=0):
# # # #         glow_levels = [0.7, 0.85, 1.0, 0.85, 0.7]
# # # #         idx = step % len(glow_levels)
# # # #         scale = glow_levels[idx]
# # # #         r, g, b = self.hex_to_rgb(color)
# # # #         glow_color = f'#{int(r * scale):02x}{int(g * scale):02x}{int(b * scale):02x}'
# # # #         label.config(fg=glow_color)
# # # #         self.root.after(150, lambda: self.animate_glow(label, color, step + 1))

# # # #     def fade_background(self, frame, start_color, end_color, step):
# # # #         steps = 20
# # # #         if step <= steps:
# # # #             start_rgb = self.hex_to_rgb(start_color)
# # # #             end_rgb = self.hex_to_rgb(end_color)
# # # #             r = int(start_rgb[0] + (end_rgb[0] - start_rgb[0]) * step / steps)
# # # #             g = int(start_rgb[1] + (end_rgb[1] - start_rgb[1]) * step / steps)
# # # #             b = int(start_rgb[2] + (end_rgb[2] - start_rgb[2]) * step / steps)
# # # #             frame.config(bg=f'#{r:02x}{g:02x}{b:02x}')
# # # #             for widget in frame.winfo_children():
# # # #                 widget.config(bg=f'#{r:02x}{g:02x}{b:02x}')
# # # #             self.root.after(50, lambda: self.fade_background(frame, start_color, end_color, step + 1))

# # # #     def hex_to_rgb(self, hex_color):
# # # #         hex_color = hex_color.lstrip('#')
# # # #         return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

# # # #     def _reset_after_game(self, overlay):
# # # #         overlay.destroy()
# # # #         self.restart_game()

# # # #     def restart_game(self):
# # # #         self.player1_score.set(0)
# # # #         self.player2_score.set(0)
# # # #         self.game_active = False
# # # #         self.current_index = 0
# # # #         self.color_sequence = []
# # # #         self.initialize_grids()
# # # #         self.start_button.config(state=tk.NORMAL)
# # # #         self.start_button.master.config(bg="#00ff88")
# # # #         self.color_display.config(bg="#0a0e27", text="PRESS\nSTART\nTO PLAY", fg="#00f5ff")

# # # # if __name__ == "__main__":
# # # #     root = tk.Tk()
# # # #     app = ColorMatchGame(root)
# # # #     root.mainloop()







# # # import tkinter as tk
# # # import random
# # # import RPi.GPIO as GPIO
# # # class ColorMatchGame:
# # #     def __init__(self, root):
# # #         self.root = root
# # #         self.root.title("⚡ Color Match Arena ⚡")

# # #         # Get screen dimensions
# # #         screen_width = self.root.winfo_screenwidth()
# # #         screen_height = self.root.winfo_screenheight()

# # #         # Set window to 90% of screen size with minimum constraints
# # #         window_width = max(1200, int(screen_width * 0.9))
# # #         window_height = max(800, int(screen_height * 0.9))

# # #         # Center the window
# # #         x = (screen_width - window_width) // 2
# # #         y = (screen_height - window_height) // 2

# # #         self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
# # #         self.root.configure(bg="#0a0e27")
# # #         self.root.minsize(1000, 700)

# # #         # Define colors
# # #         self.colors = ["#FF3366", "#00F5FF", "#00FF88", "#FFE500", "#B84EFF", "#FF6B35"]
# # #         self.color_names = ["RED", "CYAN", "GREEN", "YELLOW", "PURPLE", "ORANGE"]

# # #         # Game state
# # #         self.player1_score = tk.IntVar(value=0)
# # #         self.player2_score = tk.IntVar(value=0)
# # #         self.color_sequence = []
# # #         self.current_index = 0
# # #         self.game_active = False
# # #         self.pulse_state = 0

# # #         self.player1_buttons = []
# # #         self.player2_buttons = []
# # #         self.player1_colors = []
# # #         self.player2_colors = []

# # #         # Limit switch GPIO pin assignments
# # #         # These switches are NORMALLY PRESSED by cubes sitting on them
# # #         # When a player LIFTS a cube, the switch RELEASES (RISING edge)
# # #         self.player1_limit_switches = [17, 27, 22, 23, 24, 25]
# # #         self.player2_limit_switches = [5, 6, 13, 19, 26, 21]

# # #         # Initialize GPIO (uncomment when using real hardware)
# # #         # self.setup_gpio()

# # #         self.create_widgets()
# # #         self.initialize_grids()
# # #         self.animate_title()

# # #         self.root.bind('<Configure>', self.on_window_resize)

# # #     def setup_gpio(self):
# # #         """
# # #         Setup GPIO pins for limit switches.
# # #         IMPORTANT: Limit switches are NORMALLY PRESSED by cubes.
# # #         When a player LIFTS the cube, the switch RELEASES and triggers the action.
        
# # #         Uncomment this method and call it in __init__ when using real Raspberry Pi hardware.
# # #         """
        
# # #         GPIO.setmode(GPIO.BCM)
# # #         GPIO.setwarnings(False)
        
# # #         # Setup Player 1 (Human) limit switches
# # #         # Using PULL_DOWN because switches are normally pressed (closed circuit)
# # #         for i, pin in enumerate(self.player1_limit_switches):
# # #             GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
# # #             # RISING edge = switch released (cube lifted)
# # #             # We need to capture the index properly in the callback
# # #             GPIO.add_event_detect(
# # #                 pin, 
# # #                 GPIO.RISING, 
# # #                 callback=lambda channel, idx=i: self.on_limit_switch_released(1, idx),
# # #                 bouncetime=200  # 200ms debounce to prevent false triggers
# # #             )
        
# # #         # Setup Player 2 (RoboArm) limit switches
# # #         for i, pin in enumerate(self.player2_limit_switches):
# # #             GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
# # #             # RISING edge = switch released (cube lifted)
# # #             GPIO.add_event_detect(
# # #                 pin,
# # #                 GPIO.RISING,
# # #                 callback=lambda channel, idx=i: self.on_limit_switch_released(2, idx),
# # #                 bouncetime=200
# # #             )
# # #         pass

# # #     def on_limit_switch_released(self, player, button_index):
# # #         """
# # #         Called when a physical limit switch is RELEASED (cube lifted).
# # #         This triggers the same response as clicking the button in the GUI.
        
# # #         Args:
# # #             player: 1 for Human, 2 for RoboArm
# # #             button_index: Index of the button (0-5)
# # #         """
# # #         # Use after_idle to ensure thread safety when calling from GPIO callback
# # #         self.root.after_idle(lambda: self.on_color_click(player, button_index))

# # #     def on_window_resize(self, event):
# # #         if event.widget == self.root:
# # #             width = self.root.winfo_width()
# # #             scale = max(0.7, min(1.2, width / 1400))
# # #             title_size = int(42 * scale)
# # #             self.title_label.config(font=("Arial", title_size, "bold"))

# # #     def create_widgets(self):
# # #         main_frame = tk.Frame(self.root, bg="#0a0e27")
# # #         main_frame.pack(fill=tk.BOTH, expand=True)

# # #         # Header
# # #         header_frame = tk.Frame(main_frame, bg="#1a1f3a")
# # #         header_frame.pack(fill=tk.X, pady=(0, 5))

# # #         title_container = tk.Frame(header_frame, bg="#1a1f3a")
# # #         title_container.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

# # #         self.title_label = tk.Label(title_container, text="COLOR MATCH ARENA",
# # #                                     font=("Arial", 42, "bold"),
# # #                                     bg="#1a1f3a", fg="#00f5ff")
# # #         self.title_label.pack(pady=15)

# # #         subtitle = tk.Label(title_container, text="⚡ SPEED • ACCURACY • VICTORY ⚡",
# # #                             font=("Arial", 12), bg="#1a1f3a", fg="#ff3366")
# # #         subtitle.pack(pady=(0, 10))

# # #         # Game area
# # #         game_frame = tk.Frame(main_frame, bg="#0a0e27")
# # #         game_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)

# # #         game_frame.grid_columnconfigure(0, weight=2)
# # #         game_frame.grid_columnconfigure(1, weight=1)
# # #         game_frame.grid_columnconfigure(2, weight=2)
# # #         game_frame.grid_rowconfigure(0, weight=1)

# # #         # PLAYER 1 (Human)
# # #         p1_container = tk.Frame(game_frame, bg="#0a0e27")
# # #         p1_container.grid(row=0, column=0, sticky="nsew", padx=10, pady=5)

# # #         p1_outer = tk.Frame(p1_container, bg="#ff1744", relief=tk.RAISED, bd=0)
# # #         p1_outer.pack(fill=tk.X, pady=(0, 10))

# # #         p1_header = tk.Frame(p1_outer, bg="#d50000")
# # #         p1_header.pack(fill=tk.BOTH, padx=3, pady=3)

# # #         p1_label_frame = tk.Frame(p1_header, bg="#d50000")
# # #         p1_label_frame.pack(expand=True, pady=10)

# # #         p1_title = tk.Label(p1_label_frame, text="HUMAN",
# # #                             font=("Arial", 24, "bold"), bg="#d50000", fg="white")
# # #         p1_title.pack()

# # #         p1_score_frame = tk.Frame(p1_label_frame, bg="#ff1744", relief=tk.RAISED, bd=3)
# # #         p1_score_frame.pack(pady=5)

# # #         tk.Label(p1_score_frame, text="SCORE", font=("Arial", 9, "bold"),
# # #                  bg="#ff1744", fg="white").pack()
# # #         self.p1_score_display = tk.Label(p1_score_frame, textvariable=self.player1_score,
# # #                                          font=("Arial", 32, "bold"), bg="#ff1744",
# # #                                          fg="#FFD700", width=3)
# # #         self.p1_score_display.pack(padx=15, pady=5)

# # #         # Player 1 grid
# # #         grid1_outer = tk.Frame(p1_container, bg="#1a1f3a", relief=tk.RIDGE, bd=4)
# # #         grid1_outer.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)

# # #         grid1_frame = tk.Frame(grid1_outer, bg="#0a0e27")
# # #         grid1_frame.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)

# # #         for i in range(2):
# # #             grid1_frame.grid_rowconfigure(i, weight=1)
# # #         for j in range(3):
# # #             grid1_frame.grid_columnconfigure(j, weight=1)

# # #         for i in range(2):
# # #             for j in range(3):
# # #                 idx = i*3+j
# # #                 btn_outer = tk.Frame(grid1_frame, bg="#1a1f3a", relief=tk.RIDGE, bd=2)
# # #                 btn_outer.grid(row=i, column=j, padx=8, pady=8, sticky="nsew")
# # #                 btn_frame = tk.Frame(btn_outer, bg="#0f1419", relief=tk.RAISED, bd=3)
# # #                 btn_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
# # #                 btn = tk.Button(btn_frame, font=("Arial", 9, "bold"),
# # #                                 relief=tk.FLAT, bd=0, state=tk.DISABLED,
# # #                                 cursor="hand2", fg="white",
# # #                                 activeforeground="white",
# # #                                 command=lambda p=1, index=idx: self.on_color_click(p, index))
# # #                 btn.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
# # #                 self.player1_buttons.append(btn)

# # #         # CENTER AREA
# # #         center_container = tk.Frame(game_frame, bg="#0a0e27")
# # #         center_container.grid(row=0, column=1, sticky="nsew", padx=10, pady=5)

# # #         vs_outer = tk.Frame(center_container, bg="#ff3366", relief=tk.RAISED, bd=3)
# # #         vs_outer.pack(pady=10)
# # #         vs_inner = tk.Frame(vs_outer, bg="#0a0e27")
# # #         vs_inner.pack(padx=3, pady=3)
# # #         self.vs_label = tk.Label(vs_inner, text="⚔ VS ⚔", font=("Arial", 28, "bold"),
# # #                                  bg="#0a0e27", fg="#00f5ff")
# # #         self.vs_label.pack(padx=15, pady=8)

# # #         display_container = tk.Frame(center_container, bg="#0a0e27")
# # #         display_container.pack(expand=True, fill=tk.BOTH, pady=15)
# # #         display_outer1 = tk.Frame(display_container, bg="#00f5ff", relief=tk.RAISED, bd=4)
# # #         display_outer1.pack(expand=True, fill=tk.BOTH)
# # #         display_outer2 = tk.Frame(display_outer1, bg="#1a1f3a", relief=tk.RIDGE, bd=3)
# # #         display_outer2.pack(expand=True, fill=tk.BOTH, padx=3, pady=3)
# # #         display_inner = tk.Frame(display_outer2, bg="#0f1419", relief=tk.SUNKEN, bd=4)
# # #         display_inner.pack(expand=True, fill=tk.BOTH, padx=3, pady=3)

# # #         self.color_display = tk.Label(display_inner, text="PRESS\nSTART\nTO PLAY",
# # #                                       font=("Arial", 18, "bold"),
# # #                                       bg="#0a0e27", fg="#00f5ff")
# # #         self.color_display.pack(expand=True, fill=tk.BOTH, padx=8, pady=8)

# # #         btn_container = tk.Frame(center_container, bg="#0a0e27")
# # #         btn_container.pack(pady=10)

# # #         start_outer = tk.Frame(btn_container, bg="#00ff88", relief=tk.RAISED, bd=3)
# # #         start_outer.pack(pady=8)
# # #         self.start_button = tk.Button(start_outer, text="▶ START GAME",
# # #                                       font=("Arial", 16, "bold"),
# # #                                       command=self.start_game, bg="#00cc6a", fg="white",
# # #                                       activebackground="#00ff88", activeforeground="white",
# # #                                       relief=tk.FLAT, bd=0, cursor="hand2")
# # #         self.start_button.pack(padx=2, pady=2, ipadx=20, ipady=10)

# # #         restart_outer = tk.Frame(btn_container, bg="#ff6b35", relief=tk.RAISED, bd=3)
# # #         restart_outer.pack(pady=8)
# # #         self.restart_button = tk.Button(restart_outer, text="↻ RESTART",
# # #                                         font=("Arial", 16, "bold"),
# # #                                         command=self.restart_game, bg="#e64a19", fg="white",
# # #                                         activebackground="#ff6b35", activeforeground="white",
# # #                                         relief=tk.FLAT, bd=0, cursor="hand2")
# # #         self.restart_button.pack(padx=2, pady=2, ipadx=20, ipady=10)

# # #         # PLAYER 2 (RoboArm)
# # #         p2_container = tk.Frame(game_frame, bg="#0a0e27")
# # #         p2_container.grid(row=0, column=2, sticky="nsew", padx=10, pady=5)

# # #         p2_outer = tk.Frame(p2_container, bg="#00b8ff", relief=tk.RAISED, bd=0)
# # #         p2_outer.pack(fill=tk.X, pady=(0, 10))

# # #         p2_header = tk.Frame(p2_outer, bg="#0091ea")
# # #         p2_header.pack(fill=tk.BOTH, padx=3, pady=3)

# # #         p2_label_frame = tk.Frame(p2_header, bg="#0091ea")
# # #         p2_label_frame.pack(expand=True, pady=10)

# # #         p2_title = tk.Label(p2_label_frame, text="ROBOARM",
# # #                             font=("Arial", 24, "bold"), bg="#0091ea", fg="white")
# # #         p2_title.pack()

# # #         p2_score_frame = tk.Frame(p2_label_frame, bg="#00b8ff", relief=tk.RAISED, bd=3)
# # #         p2_score_frame.pack(pady=5)

# # #         tk.Label(p2_score_frame, text="SCORE", font=("Arial", 9, "bold"),
# # #                  bg="#00b8ff", fg="white").pack()
# # #         self.p2_score_display = tk.Label(p2_score_frame, textvariable=self.player2_score,
# # #                                          font=("Arial", 32, "bold"), bg="#00b8ff",
# # #                                          fg="#FFD700", width=3)
# # #         self.p2_score_display.pack(padx=15, pady=5)

# # #         # Player 2 grid
# # #         grid2_outer = tk.Frame(p2_container, bg="#1a1f3a", relief=tk.RIDGE, bd=4)
# # #         grid2_outer.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)
# # #         grid2_frame = tk.Frame(grid2_outer, bg="#0a0e27")
# # #         grid2_frame.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)
# # #         for i in range(2):
# # #             grid2_frame.grid_rowconfigure(i, weight=1)
# # #         for j in range(3):
# # #             grid2_frame.grid_columnconfigure(j, weight=1)
# # #         for i in range(2):
# # #             for j in range(3):
# # #                 idx = i*3+j
# # #                 btn_outer = tk.Frame(grid2_frame, bg="#1a1f3a", relief=tk.RIDGE, bd=2)
# # #                 btn_outer.grid(row=i, column=j, padx=8, pady=8, sticky="nsew")
# # #                 btn_frame = tk.Frame(btn_outer, bg="#0f1419", relief=tk.RAISED, bd=3)
# # #                 btn_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
# # #                 btn = tk.Button(btn_frame, font=("Arial", 9, "bold"),
# # #                                 relief=tk.FLAT, bd=0, state=tk.DISABLED,
# # #                                 cursor="hand2", fg="white",
# # #                                 activeforeground="white",
# # #                                 command=lambda p=2, index=idx: self.on_color_click(p, index))
# # #                 btn.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
# # #                 self.player2_buttons.append(btn)

# # #         footer = tk.Frame(main_frame, bg="#1a1f3a")
# # #         footer.pack(fill=tk.X, side=tk.BOTTOM)
# # #         tk.Label(footer, text="Lift the cube to select your color • First to match wins the point!",
# # #                  font=("Arial", 10), bg="#1a1f3a", fg="#00f5ff").pack(pady=10)

# # #     def animate_title(self):
# # #         colors = ["#00f5ff", "#ff3366", "#00ff88", "#ffe500"]
# # #         self.title_label.config(fg=colors[self.pulse_state % len(colors)])
# # #         self.pulse_state += 1
# # #         self.root.after(800, self.animate_title)

# # #     def initialize_grids(self):
# # #         indices = list(range(6))
# # #         self.player1_colors = random.sample(indices, 6)
# # #         self.player2_colors = random.sample(indices, 6)
# # #         for i, btn in enumerate(self.player1_buttons):
# # #             color_idx = self.player1_colors[i]
# # #             btn.config(bg=self.colors[color_idx],
# # #                        activebackground=self.colors[color_idx],
# # #                        text=f"GPIO\n{self.player1_limit_switches[i]}", state=tk.DISABLED)
# # #         for i, btn in enumerate(self.player2_buttons):
# # #             color_idx = self.player2_colors[i]
# # #             btn.config(bg=self.colors[color_idx],
# # #                        activebackground=self.colors[color_idx],
# # #                        text=f"GPIO\n{self.player2_limit_switches[i]}", state=tk.DISABLED)

# # #     def start_game(self):
# # #         self.start_button.config(state=tk.DISABLED)
# # #         self.start_button.master.config(bg="#555555")
# # #         self.game_active = True
# # #         self.color_sequence = random.sample(list(range(6)), 6)
# # #         self.current_index = 0
# # #         self.enable_grids()
# # #         self.show_current_color()
# # #         self.flash_display()

# # #     def flash_display(self, count=0):
# # #         if count < 3:
# # #             current_bg = self.color_display['bg']
# # #             self.color_display.config(bg="#ffffff" if current_bg != "#ffffff" else "#0a0e27")
# # #             self.root.after(100, lambda: self.flash_display(count + 1))
# # #         else:
# # #             self.show_current_color()

# # #     def show_current_color(self):
# # #         if self.current_index < len(self.color_sequence):
# # #             color_idx = self.color_sequence[self.current_index]
# # #             current_color = self.colors[color_idx]
# # #             color_name = self.color_names[color_idx]
# # #             self.color_display.config(bg=current_color, text=color_name, fg="white",
# # #                                       font=("Arial", 24, "bold"))
# # #         else:
# # #             self.end_game()

# # #     def enable_grids(self):
# # #         for btn in self.player1_buttons + self.player2_buttons:
# # #             if btn['text'].startswith('GPIO'):  # Only enable buttons that haven't been used
# # #                 btn.config(state=tk.NORMAL)

# # #     def disable_grids(self):
# # #         for btn in self.player1_buttons + self.player2_buttons:
# # #             btn.config(state=tk.DISABLED)

# # #     def on_color_click(self, player, button_index):
# # #         if not self.game_active:
# # #             return
# # #         current_color_idx = self.color_sequence[self.current_index]
# # #         clicked_idx = self.player1_colors[button_index] if player == 1 else self.player2_colors[button_index]
# # #         if clicked_idx == current_color_idx:
# # #             if player == 1:
# # #                 self.player1_score.set(self.player1_score.get() + 1)
# # #                 self.animate_score(self.p1_score_display)
# # #             else:
# # #                 self.player2_score.set(self.player2_score.get() + 1)
# # #                 self.animate_score(self.p2_score_display)
# # #             self.disable_grids()
# # #             self.remove_color_from_grids(current_color_idx)
# # #             self.root.after(600, self.next_color)

# # #     def animate_score(self, label, count=0):
# # #         if count < 4:
# # #             scale = 1.2 if count % 2 == 0 else 1.0
# # #             size = int(32 * scale)
# # #             label.config(font=("Arial", size, "bold"))
# # #             self.root.after(100, lambda: self.animate_score(label, count + 1))

# # #     def remove_color_from_grids(self, color_idx):
# # #         for i, btn_color_idx in enumerate(self.player1_colors):
# # #             if btn_color_idx == color_idx:
# # #                 self.player1_buttons[i].config(bg='#1a1f3a', text="✓", fg="#00ff88", 
# # #                                               state=tk.DISABLED, activebackground='#1a1f3a')
# # #         for i, btn_color_idx in enumerate(self.player2_colors):
# # #             if btn_color_idx == color_idx:
# # #                 self.player2_buttons[i].config(bg='#1a1f3a', text="✓", fg="#00ff88", 
# # #                                               state=tk.DISABLED, activebackground='#1a1f3a')

# # #     def next_color(self):
# # #         self.current_index += 1
# # #         if self.current_index < len(self.color_sequence):
# # #             self.show_current_color()
# # #             self.enable_grids()
# # #         else:
# # #             self.end_game()

# # #     def end_game(self):
# # #         self.game_active = False
# # #         self.disable_grids()

# # #         p1 = self.player1_score.get()
# # #         p2 = self.player2_score.get()
# # #         if p1 > p2:
# # #             winner_text = "⚙️ HUMAN WINS!"
# # #             winner_color = "#00b8ff"
# # #             bg_start = "#0a1d27"
# # #             bg_target = "#030033"
# # #         elif p2 > p1:
# # #             winner_text = "🤖 ROBOARM WINS!"
# # #             winner_color = "#ff0037"
# # #             bg_start = "#270a0e"
# # #             bg_target = "#590015"
# # #         else:
# # #             winner_text = "🤝 DRAW!"
# # #             winner_color = "#ffd700"
# # #             bg_start = "#0a0e27"
# # #             bg_target = "#333300"

# # #         overlay = tk.Frame(self.root, bg=bg_start)
# # #         overlay.place(relx=0, rely=0, relwidth=1, relheight=1)

# # #         winner_label = tk.Label(
# # #             overlay, text=winner_text, font=("Arial", 60, "bold"),
# # #             fg=winner_color, bg=bg_start
# # #         )
# # #         winner_label.pack(expand=True)

# # #         score_text = f"FINAL SCORE\nHUMAN: {p1}   |   ROBOARM: {p2}"
# # #         score_label = tk.Label(
# # #             overlay, text=score_text, font=("Arial", 22, "bold"),
# # #             fg="#00f5ff", bg=bg_start
# # #         )
# # #         score_label.pack()

# # #         restart_button = tk.Button(
# # #             overlay, text="↻ PLAY AGAIN", font=("Arial", 20, "bold"),
# # #             bg=winner_color, fg="white", activebackground=winner_color,
# # #             activeforeground="white", relief=tk.FLAT, bd=0, cursor="hand2",
# # #             command=lambda: self._reset_after_game(overlay)
# # #         )
# # #         restart_button.pack(pady=30, ipadx=20, ipady=10)

# # #         self.animate_glow(winner_label, winner_color)
# # #         self.fade_background(overlay, bg_start, bg_target, 0)

# # #     def animate_glow(self, label, color, step=0):
# # #         glow_levels = [0.7, 0.85, 1.0, 0.85, 0.7]
# # #         idx = step % len(glow_levels)
# # #         scale = glow_levels[idx]
# # #         r, g, b = self.hex_to_rgb(color)
# # #         glow_color = f'#{int(r * scale):02x}{int(g * scale):02x}{int(b * scale):02x}'
# # #         label.config(fg=glow_color)
# # #         self.root.after(150, lambda: self.animate_glow(label, color, step + 1))

# # #     def fade_background(self, frame, start_color, end_color, step):
# # #         steps = 20
# # #         if step <= steps:
# # #             start_rgb = self.hex_to_rgb(start_color)
# # #             end_rgb = self.hex_to_rgb(end_color)
# # #             r = int(start_rgb[0] + (end_rgb[0] - start_rgb[0]) * step / steps)
# # #             g = int(start_rgb[1] + (end_rgb[1] - start_rgb[1]) * step / steps)
# # #             b = int(start_rgb[2] + (end_rgb[2] - start_rgb[2]) * step / steps)
# # #             frame.config(bg=f'#{r:02x}{g:02x}{b:02x}')
# # #             for widget in frame.winfo_children():
# # #                 widget.config(bg=f'#{r:02x}{g:02x}{b:02x}')
# # #             self.root.after(50, lambda: self.fade_background(frame, start_color, end_color, step + 1))

# # #     def hex_to_rgb(self, hex_color):
# # #         hex_color = hex_color.lstrip('#')
# # #         return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

# # #     def check_cubes_placed(self):
# # #         """
# # #         Check if all cubes are placed on their switches before allowing game start.
# # #         This ensures the switches are in the PRESSED state and ready to detect RISING edges.
        
# # #         Uncomment the GPIO check code when using real hardware.
# # #         """
# # #         #For GUI-only mode, just allow start immediately
# # #         all_placed = True
        
# # #         #When using real GPIO, uncomment this:
# # #         all_placed = True
# # #         # Check all switches are LOW (pressed by cubes)
# # #         for pin in self.player1_limit_switches + self.player2_limit_switches:
# # #             if GPIO.input(pin) == GPIO.HIGH:  # Switch is released (no cube)
# # #                 all_placed = False
# # #                 break
        
# # #         if all_placed:
# # #             # All cubes are placed, allow game to start
# # #             self.color_display.config(bg="#0a0e27", text="PRESS\nSTART\nTO PLAY", fg="#00f5ff")
# # #             self.start_button.config(state=tk.NORMAL)
# # #         else:
# # #             # Some cubes are missing, check again in 500ms
# # #             self.color_display.config(bg="#0a0e27", text="PLACE CUBES\nON ALL\nSWITCHES", fg="#FFE500")
# # #             self.start_button.config(state=tk.DISABLED)
# # #             self.start_button.master.config(bg="#555555")
# # #             self.root.after(500, self.check_cubes_placed)

# # #     def _reset_after_game(self, overlay):
# # #         overlay.destroy()
# # #         self.restart_game()

# # #     def restart_game(self):
# # #         self.player1_score.set(0)
# # #         self.player2_score.set(0)
# # #         self.game_active = False
# # #         self.current_index = 0
# # #         self.color_sequence = []
# # #         self.initialize_grids()
# # #         self.start_button.config(state=tk.NORMAL)
# # #         self.start_button.master.config(bg="#00ff88")
# # #         self.color_display.config(bg="#0a0e27", text="PLACE CUBES\nON ALL\nSWITCHES", fg="#FFE500")
        
# # #         # Wait for all cubes to be placed before allowing start
# # #         self.check_cubes_placed()

# # # if __name__ == "__main__":
# # #     root = tk.Tk()
# # #     app = ColorMatchGame(root)
# # #     root.mainloop()








# # import tkinter as tk
# # import random
# # # import RPi.GPIO as GPIO

# # class ColorMatchGame:
# #     def __init__(self, root):
# #         self.root = root
# #         self.root.title("⚡ Color Match Arena ⚡")

# #         # Get screen dimensions
# #         screen_width = self.root.winfo_screenwidth()
# #         screen_height = self.root.winfo_screenheight()

# #         # Set window to 90% of screen size with minimum constraints
# #         window_width = max(1200, int(screen_width * 0.9))
# #         window_height = max(800, int(screen_height * 0.9))

# #         # Center the window
# #         x = (screen_width - window_width) // 2
# #         y = (screen_height - window_height) // 2

# #         self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
# #         self.root.configure(bg="#0a0e27")
# #         self.root.minsize(1000, 700)

# #         # Define colors
# #         self.colors = ["#FF3366", "#00F5FF", "#00FF88", "#FFE500", "#B84EFF", "#FF6B35"]
# #         self.color_names = ["RED", "CYAN", "GREEN", "YELLOW", "PURPLE", "ORANGE"]

# #         # Game state
# #         self.player1_score = tk.IntVar(value=0)
# #         self.player2_score = tk.IntVar(value=0)
# #         self.color_sequence = []
# #         self.current_index = 0
# #         self.game_active = False
# #         self.pulse_state = 0

# #         self.player1_buttons = []
# #         self.player2_buttons = []
# #         self.player1_colors = []
# #         self.player2_colors = []

# #         # Limit switch GPIO pin assignments
# #         # These switches are NORMALLY OPEN (not pressed)
# #         # When a player PLACES a cube, the switch CLOSES (FALLING edge)
# #         self.player1_limit_switches = [17, 27, 22, 23, 24, 25]
# #         self.player2_limit_switches = [5, 6, 13, 19, 26, 21]

# #         # Initialize GPIO (uncomment when using real hardware)
# #         # self.setup_gpio()

# #         self.create_widgets()
# #         self.initialize_grids()
# #         self.animate_title()

# #         self.root.bind('<Configure>', self.on_window_resize)

# #     # def setup_gpio(self):
# #     #     """
# #     #     Setup GPIO pins for limit switches.
# #     #     IMPORTANT: Limit switches are NORMALLY OPEN (not pressed).
# #     #     When a player PLACES the cube, the switch CLOSES and triggers the action.
        
# #     #     Uncomment this method and call it in __init__ when using real Raspberry Pi hardware.
# #     #     """
        
# #     #     GPIO.setmode(GPIO.BCM)
# #     #     GPIO.setwarnings(False)
        
# #     #     # Setup Player 1 (Human) limit switches
# #     #     # Using PULL_UP because switches are normally open
# #     #     for i, pin in enumerate(self.player1_limit_switches):
# #     #         GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
# #     #         # FALLING edge = switch closed (cube placed)
# #     #         # We need to capture the index properly in the callback
# #     #         GPIO.add_event_detect(
# #     #             pin, 
# #     #             GPIO.FALLING, 
# #     #             callback=lambda channel, idx=i: self.on_limit_switch_pressed(1, idx),
# #     #             bouncetime=200  # 200ms debounce to prevent false triggers
# #     #         )
        
# #     #     # Setup Player 2 (RoboArm) limit switches
# #     #     for i, pin in enumerate(self.player2_limit_switches):
# #     #         GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
# #     #         # FALLING edge = switch closed (cube placed)
# #     #         GPIO.add_event_detect(
# #     #             pin,
# #     #             GPIO.FALLING,
# #     #             callback=lambda channel, idx=i: self.on_limit_switch_pressed(2, idx),
# #     #             bouncetime=200
# #     #         )

# #     def on_limit_switch_pressed(self, player, button_index):
# #         """
# #         Called when a physical limit switch is PRESSED (cube placed).
# #         This triggers the same response as clicking the button in the GUI.
        
# #         Args:
# #             player: 1 for Human, 2 for RoboArm
# #             button_index: Index of the button (0-5)
# #         """
# #         # Use after_idle to ensure thread safety when calling from GPIO callback
# #         self.root.after_idle(lambda: self.on_color_click(player, button_index))

# #     def on_window_resize(self, event):
# #         if event.widget == self.root:
# #             width = self.root.winfo_width()
# #             scale = max(0.7, min(1.2, width / 1400))
# #             title_size = int(42 * scale)
# #             self.title_label.config(font=("Arial", title_size, "bold"))

# #     def create_widgets(self):
# #         main_frame = tk.Frame(self.root, bg="#0a0e27")
# #         main_frame.pack(fill=tk.BOTH, expand=True)

# #         # Header
# #         header_frame = tk.Frame(main_frame, bg="#1a1f3a")
# #         header_frame.pack(fill=tk.X, pady=(0, 5))

# #         title_container = tk.Frame(header_frame, bg="#1a1f3a")
# #         title_container.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

# #         self.title_label = tk.Label(title_container, text="COLOR MATCH ARENA",
# #                                     font=("Arial", 42, "bold"),
# #                                     bg="#1a1f3a", fg="#00f5ff")
# #         self.title_label.pack(pady=15)

# #         subtitle = tk.Label(title_container, text="⚡ SPEED • ACCURACY • VICTORY ⚡",
# #                             font=("Arial", 12), bg="#1a1f3a", fg="#ff3366")
# #         subtitle.pack(pady=(0, 10))

# #         # Game area
# #         game_frame = tk.Frame(main_frame, bg="#0a0e27")
# #         game_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)

# #         game_frame.grid_columnconfigure(0, weight=2)
# #         game_frame.grid_columnconfigure(1, weight=1)
# #         game_frame.grid_columnconfigure(2, weight=2)
# #         game_frame.grid_rowconfigure(0, weight=1)

# #         # PLAYER 1 (Human)
# #         p1_container = tk.Frame(game_frame, bg="#0a0e27")
# #         p1_container.grid(row=0, column=0, sticky="nsew", padx=10, pady=5)

# #         p1_outer = tk.Frame(p1_container, bg="#ff1744", relief=tk.RAISED, bd=0)
# #         p1_outer.pack(fill=tk.X, pady=(0, 10))

# #         p1_header = tk.Frame(p1_outer, bg="#d50000")
# #         p1_header.pack(fill=tk.BOTH, padx=3, pady=3)

# #         p1_label_frame = tk.Frame(p1_header, bg="#d50000")
# #         p1_label_frame.pack(expand=True, pady=10)

# #         p1_title = tk.Label(p1_label_frame, text="HUMAN",
# #                             font=("Arial", 24, "bold"), bg="#d50000", fg="white")
# #         p1_title.pack()

# #         p1_score_frame = tk.Frame(p1_label_frame, bg="#ff1744", relief=tk.RAISED, bd=3)
# #         p1_score_frame.pack(pady=5)

# #         tk.Label(p1_score_frame, text="SCORE", font=("Arial", 9, "bold"),
# #                  bg="#ff1744", fg="white").pack()
# #         self.p1_score_display = tk.Label(p1_score_frame, textvariable=self.player1_score,
# #                                          font=("Arial", 32, "bold"), bg="#ff1744",
# #                                          fg="#FFD700", width=3)
# #         self.p1_score_display.pack(padx=15, pady=5)

# #         # Player 1 grid
# #         grid1_outer = tk.Frame(p1_container, bg="#1a1f3a", relief=tk.RIDGE, bd=4)
# #         grid1_outer.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)

# #         grid1_frame = tk.Frame(grid1_outer, bg="#0a0e27")
# #         grid1_frame.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)

# #         for i in range(2):
# #             grid1_frame.grid_rowconfigure(i, weight=1)
# #         for j in range(3):
# #             grid1_frame.grid_columnconfigure(j, weight=1)

# #         for i in range(2):
# #             for j in range(3):
# #                 idx = i*3+j
# #                 btn_outer = tk.Frame(grid1_frame, bg="#1a1f3a", relief=tk.RIDGE, bd=2)
# #                 btn_outer.grid(row=i, column=j, padx=8, pady=8, sticky="nsew")
# #                 btn_frame = tk.Frame(btn_outer, bg="#0f1419", relief=tk.RAISED, bd=3)
# #                 btn_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
# #                 btn = tk.Button(btn_frame, font=("Arial", 9, "bold"),
# #                                 relief=tk.FLAT, bd=0, state=tk.DISABLED,
# #                                 cursor="hand2", fg="white",
# #                                 activeforeground="white",
# #                                 command=lambda p=1, index=idx: self.on_color_click(p, index))
# #                 btn.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
# #                 self.player1_buttons.append(btn)

# #         # CENTER AREA
# #         center_container = tk.Frame(game_frame, bg="#0a0e27")
# #         center_container.grid(row=0, column=1, sticky="nsew", padx=10, pady=5)

# #         vs_outer = tk.Frame(center_container, bg="#ff3366", relief=tk.RAISED, bd=3)
# #         vs_outer.pack(pady=10)
# #         vs_inner = tk.Frame(vs_outer, bg="#0a0e27")
# #         vs_inner.pack(padx=3, pady=3)
# #         self.vs_label = tk.Label(vs_inner, text="⚔ VS ⚔", font=("Arial", 28, "bold"),
# #                                  bg="#0a0e27", fg="#00f5ff")
# #         self.vs_label.pack(padx=15, pady=8)

# #         display_container = tk.Frame(center_container, bg="#0a0e27")
# #         display_container.pack(expand=True, fill=tk.BOTH, pady=15)
# #         display_outer1 = tk.Frame(display_container, bg="#00f5ff", relief=tk.RAISED, bd=4)
# #         display_outer1.pack(expand=True, fill=tk.BOTH)
# #         display_outer2 = tk.Frame(display_outer1, bg="#1a1f3a", relief=tk.RIDGE, bd=3)
# #         display_outer2.pack(expand=True, fill=tk.BOTH, padx=3, pady=3)
# #         display_inner = tk.Frame(display_outer2, bg="#0f1419", relief=tk.SUNKEN, bd=4)
# #         display_inner.pack(expand=True, fill=tk.BOTH, padx=3, pady=3)

# #         self.color_display = tk.Label(display_inner, text="PRESS\nSTART\nTO PLAY",
# #                                       font=("Arial", 18, "bold"),
# #                                       bg="#0a0e27", fg="#00f5ff")
# #         self.color_display.pack(expand=True, fill=tk.BOTH, padx=8, pady=8)

# #         btn_container = tk.Frame(center_container, bg="#0a0e27")
# #         btn_container.pack(pady=10)

# #         start_outer = tk.Frame(btn_container, bg="#00ff88", relief=tk.RAISED, bd=3)
# #         start_outer.pack(pady=8)
# #         self.start_button = tk.Button(start_outer, text="▶ START GAME",
# #                                       font=("Arial", 16, "bold"),
# #                                       command=self.start_game, bg="#00cc6a", fg="white",
# #                                       activebackground="#00ff88", activeforeground="white",
# #                                       relief=tk.FLAT, bd=0, cursor="hand2")
# #         self.start_button.pack(padx=2, pady=2, ipadx=20, ipady=10)

# #         restart_outer = tk.Frame(btn_container, bg="#ff6b35", relief=tk.RAISED, bd=3)
# #         restart_outer.pack(pady=8)
# #         self.restart_button = tk.Button(restart_outer, text="↻ RESTART",
# #                                         font=("Arial", 16, "bold"),
# #                                         command=self.restart_game, bg="#e64a19", fg="white",
# #                                         activebackground="#ff6b35", activeforeground="white",
# #                                         relief=tk.FLAT, bd=0, cursor="hand2")
# #         self.restart_button.pack(padx=2, pady=2, ipadx=20, ipady=10)

# #         # PLAYER 2 (RoboArm)
# #         p2_container = tk.Frame(game_frame, bg="#0a0e27")
# #         p2_container.grid(row=0, column=2, sticky="nsew", padx=10, pady=5)

# #         p2_outer = tk.Frame(p2_container, bg="#00b8ff", relief=tk.RAISED, bd=0)
# #         p2_outer.pack(fill=tk.X, pady=(0, 10))

# #         p2_header = tk.Frame(p2_outer, bg="#0091ea")
# #         p2_header.pack(fill=tk.BOTH, padx=3, pady=3)

# #         p2_label_frame = tk.Frame(p2_header, bg="#0091ea")
# #         p2_label_frame.pack(expand=True, pady=10)

# #         p2_title = tk.Label(p2_label_frame, text="ROBOARM",
# #                             font=("Arial", 24, "bold"), bg="#0091ea", fg="white")
# #         p2_title.pack()

# #         p2_score_frame = tk.Frame(p2_label_frame, bg="#00b8ff", relief=tk.RAISED, bd=3)
# #         p2_score_frame.pack(pady=5)

# #         tk.Label(p2_score_frame, text="SCORE", font=("Arial", 9, "bold"),
# #                  bg="#00b8ff", fg="white").pack()
# #         self.p2_score_display = tk.Label(p2_score_frame, textvariable=self.player2_score,
# #                                          font=("Arial", 32, "bold"), bg="#00b8ff",
# #                                          fg="#FFD700", width=3)
# #         self.p2_score_display.pack(padx=15, pady=5)

# #         # Player 2 grid
# #         grid2_outer = tk.Frame(p2_container, bg="#1a1f3a", relief=tk.RIDGE, bd=4)
# #         grid2_outer.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)
# #         grid2_frame = tk.Frame(grid2_outer, bg="#0a0e27")
# #         grid2_frame.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)
# #         for i in range(2):
# #             grid2_frame.grid_rowconfigure(i, weight=1)
# #         for j in range(3):
# #             grid2_frame.grid_columnconfigure(j, weight=1)
# #         for i in range(2):
# #             for j in range(3):
# #                 idx = i*3+j
# #                 btn_outer = tk.Frame(grid2_frame, bg="#1a1f3a", relief=tk.RIDGE, bd=2)
# #                 btn_outer.grid(row=i, column=j, padx=8, pady=8, sticky="nsew")
# #                 btn_frame = tk.Frame(btn_outer, bg="#0f1419", relief=tk.RAISED, bd=3)
# #                 btn_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
# #                 btn = tk.Button(btn_frame, font=("Arial", 9, "bold"),
# #                                 relief=tk.FLAT, bd=0, state=tk.DISABLED,
# #                                 cursor="hand2", fg="white",
# #                                 activeforeground="white",
# #                                 command=lambda p=2, index=idx: self.on_color_click(p, index))
# #                 btn.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
# #                 self.player2_buttons.append(btn)

# #         footer = tk.Frame(main_frame, bg="#1a1f3a")
# #         footer.pack(fill=tk.X, side=tk.BOTTOM)
# #         tk.Label(footer, text="Place the cube on the switch to select your color • First to match wins the point!",
# #                  font=("Arial", 10), bg="#1a1f3a", fg="#00f5ff").pack(pady=10)

# #     def animate_title(self):
# #         colors = ["#00f5ff", "#ff3366", "#00ff88", "#ffe500"]
# #         self.title_label.config(fg=colors[self.pulse_state % len(colors)])
# #         self.pulse_state += 1
# #         self.root.after(800, self.animate_title)

# #     def initialize_grids(self):
# #         indices = list(range(6))
# #         self.player1_colors = random.sample(indices, 6)
# #         self.player2_colors = random.sample(indices, 6)
# #         for i, btn in enumerate(self.player1_buttons):
# #             color_idx = self.player1_colors[i]
# #             btn.config(bg=self.colors[color_idx],
# #                        activebackground=self.colors[color_idx],
# #                        text=f"GPIO\n{self.player1_limit_switches[i]}", state=tk.DISABLED)
# #         for i, btn in enumerate(self.player2_buttons):
# #             color_idx = self.player2_colors[i]
# #             btn.config(bg=self.colors[color_idx],
# #                        activebackground=self.colors[color_idx],
# #                        text=f"GPIO\n{self.player2_limit_switches[i]}", state=tk.DISABLED)

# #     def start_game(self):
# #         self.start_button.config(state=tk.DISABLED)
# #         self.start_button.master.config(bg="#555555")
# #         self.game_active = True
# #         self.color_sequence = random.sample(list(range(6)), 6)
# #         self.current_index = 0
# #         self.enable_grids()
# #         self.show_current_color()
# #         self.flash_display()

# #     def flash_display(self, count=0):
# #         if count < 3:
# #             current_bg = self.color_display['bg']
# #             self.color_display.config(bg="#ffffff" if current_bg != "#ffffff" else "#0a0e27")
# #             self.root.after(100, lambda: self.flash_display(count + 1))
# #         else:
# #             self.show_current_color()

# #     def show_current_color(self):
# #         if self.current_index < len(self.color_sequence):
# #             color_idx = self.color_sequence[self.current_index]
# #             current_color = self.colors[color_idx]
# #             color_name = self.color_names[color_idx]
# #             self.color_display.config(bg=current_color, text=color_name, fg="white",
# #                                       font=("Arial", 24, "bold"))
# #         else:
# #             self.end_game()

# #     def enable_grids(self):
# #         for btn in self.player1_buttons + self.player2_buttons:
# #             if btn['text'].startswith('GPIO'):  # Only enable buttons that haven't been used
# #                 btn.config(state=tk.NORMAL)

# #     def disable_grids(self):
# #         for btn in self.player1_buttons + self.player2_buttons:
# #             btn.config(state=tk.DISABLED)

# #     def on_color_click(self, player, button_index):
# #         if not self.game_active:
# #             return
# #         current_color_idx = self.color_sequence[self.current_index]
# #         clicked_idx = self.player1_colors[button_index] if player == 1 else self.player2_colors[button_index]
# #         if clicked_idx == current_color_idx:
# #             if player == 1:
# #                 self.player1_score.set(self.player1_score.get() + 1)
# #                 self.animate_score(self.p1_score_display)
# #             else:
# #                 self.player2_score.set(self.player2_score.get() + 1)
# #                 self.animate_score(self.p2_score_display)
# #             self.disable_grids()
# #             self.remove_color_from_grids(current_color_idx)
# #             self.root.after(600, self.next_color)

# #     def animate_score(self, label, count=0):
# #         if count < 4:
# #             scale = 1.2 if count % 2 == 0 else 1.0
# #             size = int(32 * scale)
# #             label.config(font=("Arial", size, "bold"))
# #             self.root.after(100, lambda: self.animate_score(label, count + 1))

# #     def remove_color_from_grids(self, color_idx):
# #         for i, btn_color_idx in enumerate(self.player1_colors):
# #             if btn_color_idx == color_idx:
# #                 self.player1_buttons[i].config(bg='#1a1f3a', text="✓", fg="#00ff88", 
# #                                               state=tk.DISABLED, activebackground='#1a1f3a')
# #         for i, btn_color_idx in enumerate(self.player2_colors):
# #             if btn_color_idx == color_idx:
# #                 self.player2_buttons[i].config(bg='#1a1f3a', text="✓", fg="#00ff88", 
# #                                               state=tk.DISABLED, activebackground='#1a1f3a')

# #     def next_color(self):
# #         self.current_index += 1
# #         if self.current_index < len(self.color_sequence):
# #             self.show_current_color()
# #             self.enable_grids()
# #         else:
# #             self.end_game()

# #     def end_game(self):
# #         self.game_active = False
# #         self.disable_grids()

# #         p1 = self.player1_score.get()
# #         p2 = self.player2_score.get()
# #         if p1 > p2:
# #             winner_text = "⚙️ HUMAN WINS!"
# #             winner_color = "#00b8ff"
# #             bg_start = "#0a1d27"
# #             bg_target = "#030033"
# #         elif p2 > p1:
# #             winner_text = "🤖 ROBOARM WINS!"
# #             winner_color = "#ff0037"
# #             bg_start = "#270a0e"
# #             bg_target = "#590015"
# #         else:
# #             winner_text = "🤝 DRAW!"
# #             winner_color = "#ffd700"
# #             bg_start = "#0a0e27"
# #             bg_target = "#333300"

# #         overlay = tk.Frame(self.root, bg=bg_start)
# #         overlay.place(relx=0, rely=0, relwidth=1, relheight=1)

# #         winner_label = tk.Label(
# #             overlay, text=winner_text, font=("Arial", 60, "bold"),
# #             fg=winner_color, bg=bg_start
# #         )
# #         winner_label.pack(expand=True)

# #         score_text = f"FINAL SCORE\nHUMAN: {p1}   |   ROBOARM: {p2}"
# #         score_label = tk.Label(
# #             overlay, text=score_text, font=("Arial", 22, "bold"),
# #             fg="#00f5ff", bg=bg_start
# #         )
# #         score_label.pack()

# #         restart_button = tk.Button(
# #             overlay, text="↻ PLAY AGAIN", font=("Arial", 20, "bold"),
# #             bg=winner_color, fg="white", activebackground=winner_color,
# #             activeforeground="white", relief=tk.FLAT, bd=0, cursor="hand2",
# #             command=lambda: self._reset_after_game(overlay)
# #         )
# #         restart_button.pack(pady=30, ipadx=20, ipady=10)

# #         self.animate_glow(winner_label, winner_color)
# #         self.fade_background(overlay, bg_start, bg_target, 0)

# #     def animate_glow(self, label, color, step=0):
# #         glow_levels = [0.7, 0.85, 1.0, 0.85, 0.7]
# #         idx = step % len(glow_levels)
# #         scale = glow_levels[idx]
# #         r, g, b = self.hex_to_rgb(color)
# #         glow_color = f'#{int(r * scale):02x}{int(g * scale):02x}{int(b * scale):02x}'
# #         label.config(fg=glow_color)
# #         self.root.after(150, lambda: self.animate_glow(label, color, step + 1))

# #     def fade_background(self, frame, start_color, end_color, step):
# #         steps = 20
# #         if step <= steps:
# #             start_rgb = self.hex_to_rgb(start_color)
# #             end_rgb = self.hex_to_rgb(end_color)
# #             r = int(start_rgb[0] + (end_rgb[0] - start_rgb[0]) * step / steps)
# #             g = int(start_rgb[1] + (end_rgb[1] - start_rgb[1]) * step / steps)
# #             b = int(start_rgb[2] + (end_rgb[2] - start_rgb[2]) * step / steps)
# #             frame.config(bg=f'#{r:02x}{g:02x}{b:02x}')
# #             for widget in frame.winfo_children():
# #                 widget.config(bg=f'#{r:02x}{g:02x}{b:02x}')
# #             self.root.after(50, lambda: self.fade_background(frame, start_color, end_color, step + 1))

# #     def hex_to_rgb(self, hex_color):
# #         hex_color = hex_color.lstrip('#')
# #         return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

# #     def check_cubes_removed(self):
# #         """
# #         Check if all cubes are removed from their switches before allowing game start.
# #         This ensures the switches are in the OPEN state and ready to detect FALLING edges.
        
# #         Uncomment the GPIO check code when using real hardware.
# #         """
# #         # For GUI-only mode, just allow start immediately
# #         all_removed = True
        
# #         # When using real GPIO, uncomment this:
# #         # all_removed = True
# #         # # Check all switches are HIGH (open - no cubes)
# #         # for pin in self.player1_limit_switches + self.player2_limit_switches:
# #         #     if GPIO.input(pin) == GPIO.LOW:  # Switch is pressed (cube present)
# #         #         all_removed = False
# #         #         break
        
# #         if all_removed:
# #             # All cubes are removed, allow game to start
# #             self.color_display.config(bg="#0a0e27", text="PRESS\nSTART\nTO PLAY", fg="#00f5ff")
# #             self.start_button.config(state=tk.NORMAL)
# #             self.start_button.master.config(bg="#00ff88")
# #         else:
# #             # Some cubes are still present, check again in 500ms
# #             self.color_display.config(bg="#0a0e27", text="REMOVE ALL\nCUBES FROM\nSWITCHES", fg="#FFE500")
# #             self.start_button.config(state=tk.DISABLED)
# #             self.start_button.master.config(bg="#555555")
# #             self.root.after(500, self.check_cubes_removed)

# #     def _reset_after_game(self, overlay):
# #         overlay.destroy()
# #         self.restart_game()

# #     def restart_game(self):
# #         self.player1_score.set(0)
# #         self.player2_score.set(0)
# #         self.game_active = False
# #         self.current_index = 0
# #         self.color_sequence = []
# #         self.initialize_grids()
# #         self.start_button.config(state=tk.DISABLED)
# #         self.start_button.master.config(bg="#555555")
# #         self.color_display.config(bg="#0a0e27", text="REMOVE ALL\nCUBES FROM\nSWITCHES", fg="#FFE500")
        
# #         # Wait for all cubes to be removed before allowing start
# #         self.check_cubes_removed()

# # if __name__ == "__main__":
# #     root = tk.Tk()
# #     app = ColorMatchGame(root)
# #     root.mainloop()

# from gpiozero import Button
# import tkinter as tk
# import random

# class ColorMatchGame:
#     def __init__(self, root):
#         self.root = root
#         self.root.title("⚡ Color Match Arena ⚡")

#         # Get screen dimensions
#         screen_width = self.root.winfo_screenwidth()
#         screen_height = self.root.winfo_screenheight()

#         # Set window to 90% of screen size with minimum constraints
#         window_width = max(1200, int(screen_width * 0.9))
#         window_height = max(800, int(screen_height * 0.9))

#         # Center the window
#         x = (screen_width - window_width) // 2
#         y = (screen_height - window_height) // 2

#         self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
#         self.root.configure(bg="#0a0e27")
#         self.root.minsize(1000, 700)

#         # Define colors
#         self.colors = ["#FF3366", "#00F5FF", "#00FF88", "#FFE500", "#B84EFF", "#FF6B35"]
#         self.color_names = ["RED", "CYAN", "GREEN", "YELLOW", "PURPLE", "ORANGE"]

#         # Game state
#         self.player1_score = tk.IntVar(value=0)
#         self.player2_score = tk.IntVar(value=0)
#         self.color_sequence = []
#         self.current_index = 0
#         self.game_active = False
#         self.pulse_state = 0

#         self.player1_buttons = []
#         self.player2_buttons = []
#         self.player1_colors = []
#         self.player2_colors = []

#         # Limit switch GPIO pin assignments
#         # These switches are NORMALLY OPEN (not pressed)
#         # When a player PLACES a cube, the switch CLOSES (pressed)
#         self.player1_limit_switches = [17, 27, 22, 23, 24, 25]
#         self.player2_limit_switches = [5, 6, 13, 19, 26, 21]
        
#         # GPIO Button objects (gpiozero)
#         self.player1_gpio_buttons = []
#         self.player2_gpio_buttons = []

#         # Initialize GPIO (uncomment when using real hardware)
#         self.setup_gpio()

#         self.create_widgets()
#         self.initialize_grids()
#         self.animate_title()

#         self.root.bind('<Configure>', self.on_window_resize)
#         self.root.protocol("WM_DELETE_WINDOW", self.on_close)

#     def setup_gpio(self):
#         """
#         Setup GPIO pins for limit switches using gpiozero library.
#         IMPORTANT: Limit switches are NORMALLY OPEN (not pressed).
#         When a player PLACES the cube, the switch CLOSES and triggers the action.
#         """
#         # Setup Player 1 (Human) limit switches
#         for i, pin in enumerate(self.player1_limit_switches):
#             # Create Button object with pull_up=True (same as PULL_UP in RPi.GPIO)
#             gpio_btn = Button(pin, pull_up=True, bounce_time=0.2)
#             # Assign callback when button is pressed (switch closes)
#             gpio_btn.when_pressed = lambda idx=i: self.on_limit_switch_pressed(1, idx)
#             self.player1_gpio_buttons.append(gpio_btn)
        
#         # Setup Player 2 (RoboArm) limit switches
#         for i, pin in enumerate(self.player2_limit_switches):
#             gpio_btn = Button(pin, pull_up=True, bounce_time=0.2)
#             gpio_btn.when_pressed = lambda idx=i: self.on_limit_switch_pressed(2, idx)
#             self.player2_gpio_buttons.append(gpio_btn)

#     def on_limit_switch_pressed(self, player, button_index):
#         """
#         Called when a physical limit switch is PRESSED (cube placed).
#         This triggers the same response as clicking the button in the GUI.
        
#         Args:
#             player: 1 for Human, 2 for RoboArm
#             button_index: Index of the button (0-5)
#         """
#         # Use after_idle to ensure thread safety when calling from GPIO callback
#         self.root.after_idle(lambda: self.on_color_click(player, button_index))

#     def on_window_resize(self, event):
#         if event.widget == self.root:
#             width = self.root.winfo_width()
#             scale = max(0.7, min(1.2, width / 1400))
#             title_size = int(42 * scale)
#             self.title_label.config(font=("Arial", title_size, "bold"))

#     def create_widgets(self):
#         main_frame = tk.Frame(self.root, bg="#0a0e27")
#         main_frame.pack(fill=tk.BOTH, expand=True)

#         # Header
#         header_frame = tk.Frame(main_frame, bg="#1a1f3a")
#         header_frame.pack(fill=tk.X, pady=(0, 5))

#         title_container = tk.Frame(header_frame, bg="#1a1f3a")
#         title_container.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

#         self.title_label = tk.Label(title_container, text="COLOR MATCH ARENA",
#                                     font=("Arial", 42, "bold"),
#                                     bg="#1a1f3a", fg="#00f5ff")
#         self.title_label.pack(pady=15)

#         subtitle = tk.Label(title_container, text="⚡ SPEED • ACCURACY • VICTORY ⚡",
#                             font=("Arial", 12), bg="#1a1f3a", fg="#ff3366")
#         subtitle.pack(pady=(0, 10))

#         # Game area
#         game_frame = tk.Frame(main_frame, bg="#0a0e27")
#         game_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)

#         game_frame.grid_columnconfigure(0, weight=2)
#         game_frame.grid_columnconfigure(1, weight=1)
#         game_frame.grid_columnconfigure(2, weight=2)
#         game_frame.grid_rowconfigure(0, weight=1)

#         # PLAYER 1 (Human)
#         p1_container = tk.Frame(game_frame, bg="#0a0e27")
#         p1_container.grid(row=0, column=0, sticky="nsew", padx=10, pady=5)

#         p1_outer = tk.Frame(p1_container, bg="#ff1744", relief=tk.RAISED, bd=0)
#         p1_outer.pack(fill=tk.X, pady=(0, 10))

#         p1_header = tk.Frame(p1_outer, bg="#d50000")
#         p1_header.pack(fill=tk.BOTH, padx=3, pady=3)

#         p1_label_frame = tk.Frame(p1_header, bg="#d50000")
#         p1_label_frame.pack(expand=True, pady=10)

#         p1_title = tk.Label(p1_label_frame, text="HUMAN",
#                             font=("Arial", 24, "bold"), bg="#d50000", fg="white")
#         p1_title.pack()

#         p1_score_frame = tk.Frame(p1_label_frame, bg="#ff1744", relief=tk.RAISED, bd=3)
#         p1_score_frame.pack(pady=5)

#         tk.Label(p1_score_frame, text="SCORE", font=("Arial", 9, "bold"),
#                  bg="#ff1744", fg="white").pack()
#         self.p1_score_display = tk.Label(p1_score_frame, textvariable=self.player1_score,
#                                          font=("Arial", 32, "bold"), bg="#ff1744",
#                                          fg="#FFD700", width=3)
#         self.p1_score_display.pack(padx=15, pady=5)

#         # Player 1 grid
#         grid1_outer = tk.Frame(p1_container, bg="#1a1f3a", relief=tk.RIDGE, bd=4)
#         grid1_outer.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)

#         grid1_frame = tk.Frame(grid1_outer, bg="#0a0e27")
#         grid1_frame.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)

#         for i in range(2):
#             grid1_frame.grid_rowconfigure(i, weight=1)
#         for j in range(3):
#             grid1_frame.grid_columnconfigure(j, weight=1)

#         for i in range(2):
#             for j in range(3):
#                 idx = i*3+j
#                 btn_outer = tk.Frame(grid1_frame, bg="#1a1f3a", relief=tk.RIDGE, bd=2)
#                 btn_outer.grid(row=i, column=j, padx=8, pady=8, sticky="nsew")
#                 btn_frame = tk.Frame(btn_outer, bg="#0f1419", relief=tk.RAISED, bd=3)
#                 btn_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
#                 btn = tk.Button(btn_frame, font=("Arial", 9, "bold"),
#                                 relief=tk.FLAT, bd=0, state=tk.DISABLED,
#                                 cursor="hand2", fg="white",
#                                 activeforeground="white",
#                                 command=lambda p=1, index=idx: self.on_color_click(p, index))
#                 btn.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
#                 self.player1_buttons.append(btn)

#         # CENTER AREA
#         center_container = tk.Frame(game_frame, bg="#0a0e27")
#         center_container.grid(row=0, column=1, sticky="nsew", padx=10, pady=5)

#         vs_outer = tk.Frame(center_container, bg="#ff3366", relief=tk.RAISED, bd=3)
#         vs_outer.pack(pady=10)
#         vs_inner = tk.Frame(vs_outer, bg="#0a0e27")
#         vs_inner.pack(padx=3, pady=3)
#         self.vs_label = tk.Label(vs_inner, text="⚔ VS ⚔", font=("Arial", 28, "bold"),
#                                  bg="#0a0e27", fg="#00f5ff")
#         self.vs_label.pack(padx=15, pady=8)

#         display_container = tk.Frame(center_container, bg="#0a0e27")
#         display_container.pack(expand=True, fill=tk.BOTH, pady=15)
#         display_outer1 = tk.Frame(display_container, bg="#00f5ff", relief=tk.RAISED, bd=4)
#         display_outer1.pack(expand=True, fill=tk.BOTH)
#         display_outer2 = tk.Frame(display_outer1, bg="#1a1f3a", relief=tk.RIDGE, bd=3)
#         display_outer2.pack(expand=True, fill=tk.BOTH, padx=3, pady=3)
#         display_inner = tk.Frame(display_outer2, bg="#0f1419", relief=tk.SUNKEN, bd=4)
#         display_inner.pack(expand=True, fill=tk.BOTH, padx=3, pady=3)

#         self.color_display = tk.Label(display_inner, text="REMOVE ALL\nCUBES FROM\nSWITCHES",
#                                       font=("Arial", 18, "bold"),
#                                       bg="#0a0e27", fg="#FFE500")
#         self.color_display.pack(expand=True, fill=tk.BOTH, padx=8, pady=8)

#         btn_container = tk.Frame(center_container, bg="#0a0e27")
#         btn_container.pack(pady=10)

#         start_outer = tk.Frame(btn_container, bg="#555555", relief=tk.RAISED, bd=3)
#         start_outer.pack(pady=8)
#         self.start_button = tk.Button(start_outer, text="▶ START GAME",
#                                       font=("Arial", 16, "bold"),
#                                       command=self.start_game, bg="#00cc6a", fg="white",
#                                       activebackground="#00ff88", activeforeground="white",
#                                       relief=tk.FLAT, bd=0, cursor="hand2",
#                                       state=tk.DISABLED)
#         self.start_button.pack(padx=2, pady=2, ipadx=20, ipady=10)

#         restart_outer = tk.Frame(btn_container, bg="#ff6b35", relief=tk.RAISED, bd=3)
#         restart_outer.pack(pady=8)
#         self.restart_button = tk.Button(restart_outer, text="↻ RESTART",
#                                         font=("Arial", 16, "bold"),
#                                         command=self.restart_game, bg="#e64a19", fg="white",
#                                         activebackground="#ff6b35", activeforeground="white",
#                                         relief=tk.FLAT, bd=0, cursor="hand2")
#         self.restart_button.pack(padx=2, pady=2, ipadx=20, ipady=10)

#         # PLAYER 2 (RoboArm)
#         p2_container = tk.Frame(game_frame, bg="#0a0e27")
#         p2_container.grid(row=0, column=2, sticky="nsew", padx=10, pady=5)

#         p2_outer = tk.Frame(p2_container, bg="#00b8ff", relief=tk.RAISED, bd=0)
#         p2_outer.pack(fill=tk.X, pady=(0, 10))

#         p2_header = tk.Frame(p2_outer, bg="#0091ea")
#         p2_header.pack(fill=tk.BOTH, padx=3, pady=3)

#         p2_label_frame = tk.Frame(p2_header, bg="#0091ea")
#         p2_label_frame.pack(expand=True, pady=10)

#         p2_title = tk.Label(p2_label_frame, text="ROBOARM",
#                             font=("Arial", 24, "bold"), bg="#0091ea", fg="white")
#         p2_title.pack()

#         p2_score_frame = tk.Frame(p2_label_frame, bg="#00b8ff", relief=tk.RAISED, bd=3)
#         p2_score_frame.pack(pady=5)

#         tk.Label(p2_score_frame, text="SCORE", font=("Arial", 9, "bold"),
#                  bg="#00b8ff", fg="white").pack()
#         self.p2_score_display = tk.Label(p2_score_frame, textvariable=self.player2_score,
#                                          font=("Arial", 32, "bold"), bg="#00b8ff",
#                                          fg="#FFD700", width=3)
#         self.p2_score_display.pack(padx=15, pady=5)

#         # Player 2 grid
#         grid2_outer = tk.Frame(p2_container, bg="#1a1f3a", relief=tk.RIDGE, bd=4)
#         grid2_outer.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)
#         grid2_frame = tk.Frame(grid2_outer, bg="#0a0e27")
#         grid2_frame.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)
#         for i in range(2):
#             grid2_frame.grid_rowconfigure(i, weight=1)
#         for j in range(3):
#             grid2_frame.grid_columnconfigure(j, weight=1)
#         for i in range(2):
#             for j in range(3):
#                 idx = i*3+j
#                 btn_outer = tk.Frame(grid2_frame, bg="#1a1f3a", relief=tk.RIDGE, bd=2)
#                 btn_outer.grid(row=i, column=j, padx=8, pady=8, sticky="nsew")
#                 btn_frame = tk.Frame(btn_outer, bg="#0f1419", relief=tk.RAISED, bd=3)
#                 btn_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
#                 btn = tk.Button(btn_frame, font=("Arial", 9, "bold"),
#                                 relief=tk.FLAT, bd=0, state=tk.DISABLED,
#                                 cursor="hand2", fg="white",
#                                 activeforeground="white",
#                                 command=lambda p=2, index=idx: self.on_color_click(p, index))
#                 btn.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
#                 self.player2_buttons.append(btn)

#         footer = tk.Frame(main_frame, bg="#1a1f3a")
#         footer.pack(fill=tk.X, side=tk.BOTTOM)
#         tk.Label(footer, text="Place the cube on the switch to select your color • First to match wins the point!",
#                  font=("Arial", 10), bg="#1a1f3a", fg="#00f5ff").pack(pady=10)
        
#         # Start checking for cubes to be removed on startup
#         self.check_cubes_removed()

#     def animate_title(self):
#         colors = ["#00f5ff", "#ff3366", "#00ff88", "#ffe500"]
#         self.title_label.config(fg=colors[self.pulse_state % len(colors)])
#         self.pulse_state += 1
#         self.root.after(800, self.animate_title)

#     def initialize_grids(self):
#         indices = list(range(6))
#         self.player1_colors = random.sample(indices, 6)
#         self.player2_colors = random.sample(indices, 6)
#         for i, btn in enumerate(self.player1_buttons):
#             color_idx = self.player1_colors[i]
#             btn.config(bg=self.colors[color_idx],
#                        activebackground=self.colors[color_idx],
#                        text=f"GPIO\n{self.player1_limit_switches[i]}", state=tk.DISABLED)
#         for i, btn in enumerate(self.player2_buttons):
#             color_idx = self.player2_colors[i]
#             btn.config(bg=self.colors[color_idx],
#                        activebackground=self.colors[color_idx],
#                        text=f"GPIO\n{self.player2_limit_switches[i]}", state=tk.DISABLED)

#     def start_game(self):
#         self.start_button.config(state=tk.DISABLED)
#         self.start_button.master.config(bg="#555555")
#         self.game_active = True
#         self.color_sequence = random.sample(list(range(6)), 6)
#         self.current_index = 0
#         self.enable_grids()
#         self.show_current_color()
#         self.flash_display()

#     def flash_display(self, count=0):
#         if count < 3:
#             current_bg = self.color_display['bg']
#             self.color_display.config(bg="#ffffff" if current_bg != "#ffffff" else "#0a0e27")
#             self.root.after(100, lambda: self.flash_display(count + 1))
#         else:
#             self.show_current_color()

#     def show_current_color(self):
#         if self.current_index < len(self.color_sequence):
#             color_idx = self.color_sequence[self.current_index]
#             current_color = self.colors[color_idx]
#             color_name = self.color_names[color_idx]
#             self.color_display.config(bg=current_color, text=color_name, fg="white",
#                                       font=("Arial", 24, "bold"))
#         else:
#             self.end_game()

#     def enable_grids(self):
#         for btn in self.player1_buttons + self.player2_buttons:
#             if btn['text'].startswith('GPIO'):  # Only enable buttons that haven't been used
#                 btn.config(state=tk.NORMAL)

#     def disable_grids(self):
#         for btn in self.player1_buttons + self.player2_buttons:
#             btn.config(state=tk.DISABLED)

#     def on_color_click(self, player, button_index):
#         if not self.game_active:
#             return
#         current_color_idx = self.color_sequence[self.current_index]
#         clicked_idx = self.player1_colors[button_index] if player == 1 else self.player2_colors[button_index]
#         if clicked_idx == current_color_idx:
#             if player == 1:
#                 self.player1_score.set(self.player1_score.get() + 1)
#                 self.animate_score(self.p1_score_display)
#             else:
#                 self.player2_score.set(self.player2_score.get() + 1)
#                 self.animate_score(self.p2_score_display)
#             self.disable_grids()
#             self.remove_color_from_grids(current_color_idx)
#             self.root.after(600, self.next_color)

#     def animate_score(self, label, count=0):
#         if count < 4:
#             scale = 1.2 if count % 2 == 0 else 1.0
#             size = int(32 * scale)
#             label.config(font=("Arial", size, "bold"))
#             self.root.after(100, lambda: self.animate_score(label, count + 1))

#     def remove_color_from_grids(self, color_idx):
#         for i, btn_color_idx in enumerate(self.player1_colors):
#             if btn_color_idx == color_idx:
#                 self.player1_buttons[i].config(bg='#1a1f3a', text="✓", fg="#00ff88", 
#                                               state=tk.DISABLED, activebackground='#1a1f3a')
#         for i, btn_color_idx in enumerate(self.player2_colors):
#             if btn_color_idx == color_idx:
#                 self.player2_buttons[i].config(bg='#1a1f3a', text="✓", fg="#00ff88", 
#                                               state=tk.DISABLED, activebackground='#1a1f3a')

#     def next_color(self):
#         self.current_index += 1
#         if self.current_index < len(self.color_sequence):
#             self.show_current_color()
#             self.enable_grids()
#         else:
#             self.end_game()

#     def end_game(self):
#         self.game_active = False
#         self.disable_grids()

#         p1 = self.player1_score.get()
#         p2 = self.player2_score.get()
#         if p1 > p2:
#             winner_text = "⚙️ HUMAN WINS!"
#             winner_color = "#00b8ff"
#             bg_start = "#0a1d27"
#             bg_target = "#030033"
#         elif p2 > p1:
#             winner_text = "🤖 ROBOARM WINS!"
#             winner_color = "#ff0037"
#             bg_start = "#270a0e"
#             bg_target = "#590015"
#         else:
#             winner_text = "🤝 DRAW!"
#             winner_color = "#ffd700"
#             bg_start = "#0a0e27"
#             bg_target = "#333300"

#         overlay = tk.Frame(self.root, bg=bg_start)
#         overlay.place(relx=0, rely=0, relwidth=1, relheight=1)

#         winner_label = tk.Label(
#             overlay, text=winner_text, font=("Arial", 60, "bold"),
#             fg=winner_color, bg=bg_start
#         )
#         winner_label.pack(expand=True)

#         score_text = f"FINAL SCORE\nHUMAN: {p1}   |   ROBOARM: {p2}"
#         score_label = tk.Label(
#             overlay, text=score_text, font=("Arial", 22, "bold"),
#             fg="#00f5ff", bg=bg_start
#         )
#         score_label.pack()

#         restart_button = tk.Button(
#             overlay, text="↻ PLAY AGAIN", font=("Arial", 20, "bold"),
#             bg=winner_color, fg="white", activebackground=winner_color,
#             activeforeground="white", relief=tk.FLAT, bd=0, cursor="hand2",
#             command=lambda: self._reset_after_game(overlay)
#         )
#         restart_button.pack(pady=30, ipadx=20, ipady=10)

#         self.animate_glow(winner_label, winner_color)
#         self.fade_background(overlay, bg_start, bg_target, 0)

#     def animate_glow(self, label, color, step=0):
#         glow_levels = [0.7, 0.85, 1.0, 0.85, 0.7]
#         idx = step % len(glow_levels)
#         scale = glow_levels[idx]
#         r, g, b = self.hex_to_rgb(color)
#         glow_color = f'#{int(r * scale):02x}{int(g * scale):02x}{int(b * scale):02x}'
#         label.config(fg=glow_color)
#         self.root.after(150, lambda: self.animate_glow(label, color, step + 1))

#     def fade_background(self, frame, start_color, end_color, step):
#         steps = 20
#         if step <= steps:
#             start_rgb = self.hex_to_rgb(start_color)
#             end_rgb = self.hex_to_rgb(end_color)
#             r = int(start_rgb[0] + (end_rgb[0] - start_rgb[0]) * step / steps)
#             g = int(start_rgb[1] + (end_rgb[1] - start_rgb[1]) * step / steps)
#             b = int(start_rgb[2] + (end_rgb[2] - start_rgb[2]) * step / steps)
#             frame.config(bg=f'#{r:02x}{g:02x}{b:02x}')
#             for widget in frame.winfo_children():
#                 widget.config(bg=f'#{r:02x}{g:02x}{b:02x}')
#             self.root.after(50, lambda: self.fade_background(frame, start_color, end_color, step + 1))

#     def hex_to_rgb(self, hex_color):
#         hex_color = hex_color.lstrip('#')
#         return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

#     def check_cubes_removed(self):
#         """
#         Check if all cubes are removed from their switches before allowing game start.
#         This ensures the switches are in the OPEN state and ready to detect when cubes are placed.
#         """
#         all_removed = True
        
#         # Check all switches are not pressed (open - no cubes)
#         for gpio_btn in self.player1_gpio_buttons + self.player2_gpio_buttons:
#             if gpio_btn.is_pressed:  # Switch is closed (cube present)
#                 all_removed = False
#                 break
        
#         if all_removed:
#             # All cubes are removed, allow game to start
#             self.color_display.config(bg="#0a0e27", text="PRESS\nSTART\nTO PLAY", fg="#00f5ff")
#             self.start_button.config(state=tk.NORMAL)
#             self.start_button.master.config(bg="#00ff88")
#         else:
#             # Some cubes are still present, check again in 500ms
#             self.color_display.config(bg="#0a0e27", text="REMOVE ALL\nCUBES FROM\nSWITCHES", fg="#FFE500")
#             self.start_button.config(state=tk.DISABLED)
#             self.start_button.master.config(bg="#555555")
#             self.root.after(500, self.check_cubes_removed)

#     def _reset_after_game(self, overlay):
#         overlay.destroy()
#         self.restart_game()

#     def restart_game(self):
#         self.player1_score.set(0)
#         self.player2_score.set(0)
#         self.game_active = False
#         self.current_index = 0
#         self.color_sequence = []
#         self.initialize_grids()
#         self.start_button.config(state=tk.DISABLED)
#         self.start_button.master.config(bg="#555555")
#         self.color_display.config(bg="#0a0e27", text="REMOVE ALL\nCUBES FROM\nSWITCHES", fg="#FFE500")
        
#         # Wait for all cubes to be removed before allowing start
#         self.check_cubes_removed()

#     def on_close(self):
#         """Clean up GPIO resources when closing the application."""
#         # gpiozero handles cleanup automatically, but we can be explicit
#         for gpio_btn in self.player1_gpio_buttons + self.player2_gpio_buttons:
#             gpio_btn.close()
#         self.root.destroy()

# if __name__ == "__main__":
#     root = tk.Tk()
#     app = ColorMatchGame(root)
#     root.mainloop()








#PLICATIA CU TIMER SI VARIABILE
import tkinter as tk
import random
# import RPi.GPIO as GPIO

class ColorMatchGame:
    def __init__(self, root):
        self.root = root
        self.root.title("⚡ Color Match Arena ⚡")

        # Get screen dimensions
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()

        # Set window to 90% of screen size with minimum constraints
        window_width = max(1200, int(screen_width * 0.9))
        window_height = max(800, int(screen_height * 0.9))

        # Center the window
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2

        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
        self.root.configure(bg="#0a0e27")
        self.root.minsize(1000, 700)

        # Define colors
        self.colors = ["cyan", "orange", "forest green", "light gray", "red", "blue"]
        self.color_names = ["CYAN", "ORANGE", "FOREST GREEN", "LIGHT GRAY", "RED", "BLUE"]

        # Game state
        self.player1_score = tk.IntVar(value=0)
        self.player2_score = tk.IntVar(value=0)
        self.color_sequence = []
        self.current_index = 0
        self.game_active = False
        self.pulse_state = 0
        self.countdown_job = None
        self.initial_countdown_job = None

        # --- NEW VARIABLES ---
        # Variables for RoboArm side color names
        self.BOX_1 = ""
        self.BOX_2 = ""
        self.BOX_3 = ""
        self.BOX_4 = ""
        self.BOX_5 = ""
        self.BOX_6 = ""

        # Variable to track the current color to be matched
        self.COLOR_NOW = ""
        # --------------------

        self.player1_buttons = []
        self.player2_buttons = []
        self.player1_colors = []
        self.player2_colors = []

        # Limit switch GPIO pin assignments
        self.player1_limit_switches = [17, 27, 22, 23, 24, 25]
        self.player2_limit_switches = [5, 6, 13, 19, 26, 21]

        # self.setup_gpio()
        self.create_widgets()
        self.initialize_grids()
        self.animate_title()
        self.root.bind('<Configure>', self.on_window_resize)

    # def setup_gpio(self):
    #     """
    #     Setup GPIO pins for limit switches.
    #     IMPORTANT: Limit switches are NORMALLY OPEN (not pressed).
    #     When a player PLACES the cube, the switch CLOSES and triggers the action.
        
    #     Uncomment this method and call it in __init__ when using real Raspberry Pi hardware.
    #     """
        
    #     GPIO.setmode(GPIO.BCM)
    #     GPIO.setwarnings(False)
        
    #     # Setup Player 1 (Human) limit switches
    #     # Using PULL_UP because switches are normally open
    #     for i, pin in enumerate(self.player1_limit_switches):
    #         GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
    #         # FALLING edge = switch closed (cube placed)
    #         # We need to capture the index properly in the callback
    #         GPIO.add_event_detect(
    #             pin, 
    #             GPIO.FALLING, 
    #             callback=lambda channel, idx=i: self.on_limit_switch_pressed(1, idx),
    #             bouncetime=200  # 200ms debounce to prevent false triggers
    #         )
        
    #     # Setup Player 2 (RoboArm) limit switches
    #     for i, pin in enumerate(self.player2_limit_switches):
    #         GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
    #         # FALLING edge = switch closed (cube placed)
    #         GPIO.add_event_detect(
    #             pin,
    #             GPIO.FALLING,
    #             callback=lambda channel, idx=i: self.on_limit_switch_pressed(2, idx),
    #             bouncetime=200
    #         )

    def on_limit_switch_pressed(self, player, button_index):
        self.root.after_idle(lambda: self.on_color_click(player, button_index))

    def on_window_resize(self, event):
        if event.widget == self.root:
            width = self.root.winfo_width()
            scale = max(0.7, min(1.2, width / 1400))
            title_size = int(42 * scale)
            self.title_label.config(font=("Arial", title_size, "bold"))

    def create_widgets(self):
        main_frame = tk.Frame(self.root, bg="#0a0e27")
        main_frame.pack(fill=tk.BOTH, expand=True)
        header_frame = tk.Frame(main_frame, bg="#1a1f3a")
        header_frame.pack(fill=tk.X, pady=(0, 5))
        title_container = tk.Frame(header_frame, bg="#1a1f3a")
        title_container.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        self.title_label = tk.Label(title_container, text="COLOR MATCH ARENA", font=("Arial", 42, "bold"), bg="#1a1f3a", fg="cyan")
        self.title_label.pack(pady=15)
        subtitle = tk.Label(title_container, text="⚡ SPEED • ACCURACY • VICTORY ⚡", font=("Arial", 12), bg="#1a1f3a", fg="red")
        subtitle.pack(pady=(0, 10))
        game_frame = tk.Frame(main_frame, bg="#0a0e27")
        game_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)
        game_frame.grid_columnconfigure(0, weight=2)
        game_frame.grid_columnconfigure(1, weight=1)
        game_frame.grid_columnconfigure(2, weight=2)
        game_frame.grid_rowconfigure(0, weight=1)
        p1_container = tk.Frame(game_frame, bg="#0a0e27")
        p1_container.grid(row=0, column=0, sticky="nsew", padx=10, pady=5)
        p1_outer = tk.Frame(p1_container, bg="#ff1744", relief=tk.RAISED, bd=0)
        p1_outer.pack(fill=tk.X, pady=(0, 10))
        p1_header = tk.Frame(p1_outer, bg="#d50000")
        p1_header.pack(fill=tk.BOTH, padx=3, pady=3)
        p1_label_frame = tk.Frame(p1_header, bg="#d50000")
        p1_label_frame.pack(expand=True, pady=10)
        p1_title = tk.Label(p1_label_frame, text="HUMAN", font=("Arial", 24, "bold"), bg="#d50000", fg="white")
        p1_title.pack()
        p1_score_frame = tk.Frame(p1_label_frame, bg="#ff1744", relief=tk.RAISED, bd=3)
        p1_score_frame.pack(pady=5)
        tk.Label(p1_score_frame, text="SCORE", font=("Arial", 9, "bold"), bg="#ff1744", fg="white").pack()
        self.p1_score_display = tk.Label(p1_score_frame, textvariable=self.player1_score, font=("Arial", 32, "bold"), bg="#ff1744", fg="#FFD700", width=3)
        self.p1_score_display.pack(padx=15, pady=5)
        grid1_outer = tk.Frame(p1_container, bg="#1a1f3a", relief=tk.RIDGE, bd=4)
        grid1_outer.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)
        grid1_frame = tk.Frame(grid1_outer, bg="#0a0e27")
        grid1_frame.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)
        for i in range(2):
            grid1_frame.grid_rowconfigure(i, weight=1)
        for j in range(3):
            grid1_frame.grid_columnconfigure(j, weight=1)
        for i in range(2):
            for j in range(3):
                idx = i*3+j
                btn_outer = tk.Frame(grid1_frame, bg="#1a1f3a", relief=tk.RIDGE, bd=2)
                btn_outer.grid(row=i, column=j, padx=8, pady=8, sticky="nsew")
                btn_frame = tk.Frame(btn_outer, bg="#0f1419", relief=tk.RAISED, bd=3)
                btn_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
                btn = tk.Button(btn_frame, font=("Arial", 9, "bold"), relief=tk.FLAT, bd=0, state=tk.DISABLED, cursor="hand2", fg="white", activeforeground="white", command=lambda p=1, index=idx: self.on_color_click(p, index))
                btn.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
                self.player1_buttons.append(btn)
        center_container = tk.Frame(game_frame, bg="#0a0e27")
        center_container.grid(row=0, column=1, sticky="nsew", padx=10, pady=5)
        vs_outer = tk.Frame(center_container, bg="red", relief=tk.RAISED, bd=3)
        vs_outer.pack(pady=10)
        vs_inner = tk.Frame(vs_outer, bg="#0a0e27")
        vs_inner.pack(padx=3, pady=3)
        self.vs_label = tk.Label(vs_inner, text="⚔ VS ⚔", font=("Arial", 28, "bold"), bg="#0a0e27", fg="cyan")
        self.vs_label.pack(padx=15, pady=8)
        display_container = tk.Frame(center_container, bg="#0a0e27")
        display_container.pack(expand=True, fill=tk.BOTH, pady=15)
        display_outer1 = tk.Frame(display_container, bg="cyan", relief=tk.RAISED, bd=4)
        display_outer1.pack(expand=True, fill=tk.BOTH)
        display_outer2 = tk.Frame(display_outer1, bg="#1a1f3a", relief=tk.RIDGE, bd=3)
        display_outer2.pack(expand=True, fill=tk.BOTH, padx=3, pady=3)
        display_inner = tk.Frame(display_outer2, bg="#0f1419", relief=tk.SUNKEN, bd=4)
        display_inner.pack(expand=True, fill=tk.BOTH, padx=3, pady=3)
        self.color_display = tk.Label(display_inner, text="PRESS\nSTART\nTO PLAY", font=("Arial", 18, "bold"), bg="#0a0e27", fg="cyan")
        self.color_display.pack(expand=True, fill=tk.BOTH, padx=8, pady=8)
        btn_container = tk.Frame(center_container, bg="#0a0e27")
        btn_container.pack(pady=10)
        start_outer = tk.Frame(btn_container, bg="forest green", relief=tk.RAISED, bd=3)
        start_outer.pack(pady=8)
        self.start_button = tk.Button(start_outer, text="▶ START GAME", font=("Arial", 16, "bold"), command=self.start_game, bg="#228B22", fg="white", activebackground="forest green", activeforeground="white", relief=tk.FLAT, bd=0, cursor="hand2")
        self.start_button.pack(padx=2, pady=2, ipadx=20, ipady=10)
        restart_outer = tk.Frame(btn_container, bg="orange", relief=tk.RAISED, bd=3)
        restart_outer.pack(pady=8)
        self.restart_button = tk.Button(restart_outer, text="↻ RESTART", font=("Arial", 16, "bold"), command=self.restart_game, bg="#e64a19", fg="white", activebackground="orange", activeforeground="white", relief=tk.FLAT, bd=0, cursor="hand2")
        self.restart_button.pack(padx=2, pady=2, ipadx=20, ipady=10)
        p2_container = tk.Frame(game_frame, bg="#0a0e27")
        p2_container.grid(row=0, column=2, sticky="nsew", padx=10, pady=5)
        p2_outer = tk.Frame(p2_container, bg="#00b8ff", relief=tk.RAISED, bd=0)
        p2_outer.pack(fill=tk.X, pady=(0, 10))
        p2_header = tk.Frame(p2_outer, bg="#0091ea")
        p2_header.pack(fill=tk.BOTH, padx=3, pady=3)
        p2_label_frame = tk.Frame(p2_header, bg="#0091ea")
        p2_label_frame.pack(expand=True, pady=10)
        p2_title = tk.Label(p2_label_frame, text="ROBOARM", font=("Arial", 24, "bold"), bg="#0091ea", fg="white")
        p2_title.pack()
        p2_score_frame = tk.Frame(p2_label_frame, bg="#00b8ff", relief=tk.RAISED, bd=3)
        p2_score_frame.pack(pady=5)
        tk.Label(p2_score_frame, text="SCORE", font=("Arial", 9, "bold"), bg="#00b8ff", fg="white").pack()
        self.p2_score_display = tk.Label(p2_score_frame, textvariable=self.player2_score, font=("Arial", 32, "bold"), bg="#00b8ff", fg="#FFD700", width=3)
        self.p2_score_display.pack(padx=15, pady=5)
        grid2_outer = tk.Frame(p2_container, bg="#1a1f3a", relief=tk.RIDGE, bd=4)
        grid2_outer.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)
        grid2_frame = tk.Frame(grid2_outer, bg="#0a0e27")
        grid2_frame.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)
        for i in range(2):
            grid2_frame.grid_rowconfigure(i, weight=1)
        for j in range(3):
            grid2_frame.grid_columnconfigure(j, weight=1)
        for i in range(2):
            for j in range(3):
                idx = i*3+j
                btn_outer = tk.Frame(grid2_frame, bg="#1a1f3a", relief=tk.RIDGE, bd=2)
                btn_outer.grid(row=i, column=j, padx=8, pady=8, sticky="nsew")
                btn_frame = tk.Frame(btn_outer, bg="#0f1419", relief=tk.RAISED, bd=3)
                btn_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
                btn = tk.Button(btn_frame, font=("Arial", 9, "bold"), relief=tk.FLAT, bd=0, state=tk.DISABLED, cursor="hand2", fg="white", activeforeground="white", command=lambda p=2, index=idx: self.on_color_click(p, index))
                btn.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
                self.player2_buttons.append(btn)
        footer = tk.Frame(main_frame, bg="#1a1f3a")
        footer.pack(fill=tk.X, side=tk.BOTTOM)
        tk.Label(footer, text="Place the cube on the switch to select your color • First to match wins the point!", font=("Arial", 10), bg="#1a1f3a", fg="cyan").pack(pady=10)

    def animate_title(self):
        colors = ["cyan", "red", "forest green", "orange"]
        self.title_label.config(fg=colors[self.pulse_state % len(colors)])
        self.pulse_state += 1
        self.root.after(800, self.animate_title)

    def initialize_grids(self):
        indices = list(range(6))
        self.player1_colors = random.sample(indices, 6)
        self.player2_colors = random.sample(indices, 6)

        # --- UPDATE ROBOARM BOX VARIABLES ---
        self.BOX_1 = self.color_names[self.player2_colors[0]]
        self.BOX_2 = self.color_names[self.player2_colors[3]] # Corrected order
        self.BOX_3 = self.color_names[self.player2_colors[1]] # Corrected order
        self.BOX_4 = self.color_names[self.player2_colors[4]] # Corrected order
        self.BOX_5 = self.color_names[self.player2_colors[2]] # Corrected order
        self.BOX_6 = self.color_names[self.player2_colors[5]] # Corrected order

        print("--- RoboArm Grid Initialized ---")
        print(f"BOX_1: {self.BOX_1}, BOX_2: {self.BOX_2}, BOX_3: {self.BOX_3}")
        print(f"BOX_4: {self.BOX_4}, BOX_5: {self.BOX_5}, BOX_6: {self.BOX_6}")
        print("---------------------------------")
        # ------------------------------------

        for i, btn in enumerate(self.player1_buttons):
            color_idx = self.player1_colors[i]
            btn.config(bg=self.colors[color_idx], activebackground=self.colors[color_idx], text=f"GPIO\n{self.player1_limit_switches[i]}", state=tk.DISABLED)
        for i, btn in enumerate(self.player2_buttons):
            color_idx = self.player2_colors[i]
            btn.config(bg=self.colors[color_idx], activebackground=self.colors[color_idx], text=f"GPIO\n{self.player2_limit_switches[i]}", state=tk.DISABLED)

    def start_game(self):
        self.start_button.config(state=tk.DISABLED)
        self.start_button.master.config(bg="#555555")
        self.game_active = True
        self.color_sequence = random.sample(list(range(6)), 6)
        self.current_index = 0
        
        # MODIFIED: Start with a countdown before the first color
        self.start_initial_countdown(3)

    def start_initial_countdown(self, seconds):
        if seconds > 0:
            self.color_display.config(text=f"Game starts in\n{seconds}", font=("Arial", 24, "bold"), bg="#0a0e27", fg="white")
            self.initial_countdown_job = self.root.after(1000, lambda: self.start_initial_countdown(seconds - 1))
        else:
            self.enable_grids()
            self.show_current_color()

    def show_current_color(self):
        if self.current_index < len(self.color_sequence):
            color_idx = self.color_sequence[self.current_index]
            current_color = self.colors[color_idx]
            color_name = self.color_names[color_idx]
            
            # --- UPDATE COLOR_NOW VARIABLE ---
            self.COLOR_NOW = color_name
            print(f"COLOR_NOW updated to: {self.COLOR_NOW}")
            # ---------------------------------
            
            self.color_display.config(bg=current_color, text=color_name, fg="white", font=("Arial", 24, "bold"))
        else:
            self.end_game()

    def enable_grids(self):
        for btn in self.player1_buttons + self.player2_buttons:
            if btn['text'].startswith('GPIO'):
                btn.config(state=tk.NORMAL)

    def disable_grids(self):
        for btn in self.player1_buttons + self.player2_buttons:
            btn.config(state=tk.DISABLED)

    def on_color_click(self, player, button_index):
        if not self.game_active:
            return
        current_color_idx = self.color_sequence[self.current_index]
        clicked_idx = self.player1_colors[button_index] if player == 1 else self.player2_colors[button_index]
        
        if clicked_idx == current_color_idx:
            if player == 1:
                self.player1_score.set(self.player1_score.get() + 1)
                self.animate_score(self.p1_score_display)
            else:
                self.player2_score.set(self.player2_score.get() + 1)
                self.animate_score(self.p2_score_display)
            
            self.disable_grids()
            self.remove_color_from_grids(current_color_idx)

            # MODIFIED: Check if it's the last color before starting countdown
            if self.current_index < len(self.color_sequence) - 1:
                self.start_countdown(5)
            else:
                # It's the last color, go to end game screen after a short delay
                self.root.after(600, self.next_color)

    def start_countdown(self, seconds):
        if seconds > 0:
            self.color_display.config(text=str(seconds), font=("Arial", 48, "bold"), bg="#0a0e27", fg="white")
            self.countdown_job = self.root.after(1000, lambda: self.start_countdown(seconds - 1))
        else:
            self.next_color()

    def animate_score(self, label, count=0):
        if count < 4:
            scale = 1.2 if count % 2 == 0 else 1.0
            size = int(32 * scale)
            label.config(font=("Arial", size, "bold"))
            self.root.after(100, lambda: self.animate_score(label, count + 1))

    def remove_color_from_grids(self, color_idx):
        for i, btn_color_idx in enumerate(self.player1_colors):
            if btn_color_idx == color_idx:
                self.player1_buttons[i].config(bg='#1a1f3a', text="✓", fg="forest green", state=tk.DISABLED, activebackground='#1a1f3a')
        for i, btn_color_idx in enumerate(self.player2_colors):
            if btn_color_idx == color_idx:
                self.player2_buttons[i].config(bg='#1a1f3a', text="✓", fg="forest green", state=tk.DISABLED, activebackground='#1a1f3a')

    def next_color(self):
        self.current_index += 1
        if self.current_index < len(self.color_sequence):
            self.show_current_color()
            self.enable_grids()
        else:
            self.end_game()

    def end_game(self):
        self.game_active = False
        self.disable_grids()
        
        # --- CLEAR COLOR_NOW VARIABLE ---
        self.COLOR_NOW = ""
        print(f"End of Game. COLOR_NOW cleared.")
        # --------------------------------
        
        p1 = self.player1_score.get()
        p2 = self.player2_score.get()
        if p1 > p2:
            winner_text, winner_color, bg_start, bg_target = "⚙️ HUMAN WINS!", "blue", "#0a1d27", "#030033"
        elif p2 > p1:
            winner_text, winner_color, bg_start, bg_target = "🤖 ROBOARM WINS!", "red", "#270a0e", "#590015"
        else:
            winner_text, winner_color, bg_start, bg_target = "🤝 DRAW!", "orange", "#0a0e27", "#333300"
        overlay = tk.Frame(self.root, bg=bg_start)
        overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
        winner_label = tk.Label(overlay, text=winner_text, font=("Arial", 60, "bold"), fg=winner_color, bg=bg_start)
        winner_label.pack(expand=True)
        score_text = f"FINAL SCORE\nHUMAN: {p1}   |   ROBOARM: {p2}"
        score_label = tk.Label(overlay, text=score_text, font=("Arial", 22, "bold"), fg="cyan", bg=bg_start)
        score_label.pack()
        restart_button = tk.Button(overlay, text="↻ PLAY AGAIN", font=("Arial", 20, "bold"), bg=winner_color, fg="white", activebackground=winner_color, activeforeground="white", relief=tk.FLAT, bd=0, cursor="hand2", command=lambda: self._reset_after_game(overlay))
        restart_button.pack(pady=30, ipadx=20, ipady=10)
        self.animate_glow(winner_label, winner_color)
        self.fade_background(overlay, bg_start, bg_target, 0)

    def animate_glow(self, label, color, step=0):
        try:
            glow_levels = [0.7, 0.85, 1.0, 0.85, 0.7]
            idx = step % len(glow_levels)
            scale = glow_levels[idx]
            r_base, g_base, b_base = [x / 256 for x in self.root.winfo_rgb(color)]
            glow_color = f'#{int(r_base * scale):02x}{int(g_base * scale):02x}{int(b_base * scale):02x}'
            label.config(fg=glow_color)
            self.root.after(150, lambda: self.animate_glow(label, color, step + 1))
        except tk.TclError:
            pass # Handles error if the label is destroyed

    def fade_background(self, frame, start_color, end_color, step):
        try:
            steps = 20
            if step <= steps:
                start_rgb, end_rgb = self.hex_to_rgb(start_color), self.hex_to_rgb(end_color)
                r = int(start_rgb[0] + (end_rgb[0] - start_rgb[0]) * step / steps)
                g = int(start_rgb[1] + (end_rgb[1] - start_rgb[1]) * step / steps)
                b = int(start_rgb[2] + (end_rgb[2] - start_rgb[2]) * step / steps)
                new_bg = f'#{r:02x}{g:02x}{b:02x}'
                frame.config(bg=new_bg)
                for widget in frame.winfo_children():
                    widget.config(bg=new_bg)
                self.root.after(50, lambda: self.fade_background(frame, start_color, end_color, step + 1))
        except tk.TclError:
            pass # Handles error if the frame is destroyed

    def hex_to_rgb(self, hex_color):
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

    def check_cubes_removed(self):
        all_removed = True
        # ... (GPIO check logic would go here) ...
        if all_removed:
            self.color_display.config(bg="#0a0e27", text="PRESS\nSTART\nTO PLAY", fg="cyan")
            self.start_button.config(state=tk.NORMAL)
            self.start_button.master.config(bg="forest green")
        else:
            self.color_display.config(bg="#0a0e27", text="REMOVE ALL\nCUBES FROM\nSWITCHES", fg="orange")
            self.start_button.config(state=tk.DISABLED)
            self.start_button.master.config(bg="#555555")
            self.root.after(500, self.check_cubes_removed)

    def _reset_after_game(self, overlay):
        overlay.destroy()
        self.restart_game()

    def restart_game(self):
        if self.countdown_job:
            self.root.after_cancel(self.countdown_job)
            self.countdown_job = None
        if self.initial_countdown_job:
            self.root.after_cancel(self.initial_countdown_job)
            self.initial_countdown_job = None
        
        self.player1_score.set(0)
        self.player2_score.set(0)
        self.game_active = False
        self.current_index = 0
        self.color_sequence = []
        
        # --- CLEAR TRACKING VARIABLES ---
        self.COLOR_NOW = ""
        self.BOX_1, self.BOX_2, self.BOX_3, self.BOX_4, self.BOX_5, self.BOX_6 = "", "", "", "", "", ""
        print("\n--- Game Restarted ---")
        # ---------------------------------

        self.initialize_grids()
        self.start_button.config(state=tk.DISABLED)
        self.start_button.master.config(bg="#555555")
        self.color_display.config(bg="#0a0e27", text="REMOVE ALL\nCUBES FROM\nSWITCHES", fg="orange")
        self.check_cubes_removed()

if __name__ == "__main__":
    root = tk.Tk()
    app = ColorMatchGame(root)
    root.mainloop()