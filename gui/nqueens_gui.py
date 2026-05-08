"""
N-Queens GUI - Beautiful chess board visualization
"""

import tkinter as tk
import threading


class NQueensGUI:
    """GUI for N-Queens solver"""

    def __init__(self, parent, stats_frame, colors):
        self.parent = parent
        self.stats_frame = stats_frame
        self.colors = colors

        self.n = 8
        self.cell_size = 60
        self.canvas = None
        self.solution = None

        self.setup_ui()

    def setup_ui(self):
        """Setup N-Queens interface"""
        # Title
        title_frame = tk.Frame(self.parent, bg=self.colors['white'])
        title_frame.pack(pady=10)

        tk.Label(title_frame, text="♛ N-Queens Problem",
                font=("Arial", 22, "bold"), bg=self.colors['white'],
                fg=self.colors['dark']).pack()

        tk.Label(title_frame, text="Place N queens on N×N board with no conflicts",
                font=("Arial", 10), bg=self.colors['white'],
                fg="#666").pack()

        # Board size selector
        size_frame = tk.Frame(self.parent, bg=self.colors['white'])
        size_frame.pack(pady=8)

        tk.Label(size_frame, text="Board Size (N):",
                font=("Arial", 12, "bold"), bg=self.colors['white']).pack(side=tk.LEFT, padx=10)

        self.size_var = tk.IntVar(value=8)
        size_selector = ttk.Spinbox(size_frame, from_=4, to=12, textvariable=self.size_var,
                                    width=5, font=("Arial", 12))
        size_selector.pack(side=tk.LEFT)

        # Canvas for chess board
        canvas_frame = tk.Frame(self.parent, bg=self.colors['white'])
        canvas_frame.pack(pady=5)

        self.canvas = tk.Canvas(canvas_frame, width=360, height=360,
                               bg="#fff", highlightthickness=1,
                               highlightbackground="#ddd")
        self.canvas.pack()

        # Control buttons
        controls = tk.Frame(self.parent, bg=self.colors['white'])
        controls.pack(pady=5)

        # Algorithms
        tk.Label(controls, text="Select Algorithm:",
                font=("Arial", 11, "bold"), bg=self.colors['white'],
                fg=self.colors['dark']).grid(row=0, column=0, columnspan=3, pady=3)

        self.algorithm_var = tk.StringVar(value="bfs")
        algorithms = [
            ("BFS", "bfs"),
            ("DFS", "dfs"),
            ("Backtracking", "backtrack")
        ]

        for i, (name, value) in enumerate(algorithms):
            rb = tk.Radiobutton(controls, text=name, variable=self.algorithm_var,
                               value=value, font=("Arial", 11), bg=self.colors['white'],
                               fg=self.colors['dark'],
                               activebackground=self.colors['white'])
            rb.grid(row=1, column=i, padx=15)

        # Action buttons
        btn_frame = tk.Frame(self.parent, bg=self.colors['white'])
        btn_frame.pack(pady=5)

        tk.Button(btn_frame, text="▶️ Solve", command=self.solve_nqueens,
                 font=("Arial", 11, "bold"), bg=self.colors['success'], fg="white",
                 padx=30, pady=10, relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=5)

        tk.Button(btn_frame, text="🔄 Clear", command=self.clear_board,
                 font=("Arial", 11, "bold"), bg=self.colors['danger'], fg="white",
                 padx=20, pady=10, relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=5)

        # Draw empty board
        self.draw_board()

    def draw_board(self, queens_pos=None):
        """Draw the chess board"""
        self.canvas.delete("all")

        self.n = self.size_var.get()
        board_size = min(360, self.n * 45)
        self.cell_size = board_size // self.n

        # Resize canvas
        self.canvas.config(width=board_size, height=board_size)

        # Draw chess board
        for i in range(self.n):
            for j in range(self.n):
                x1 = j * self.cell_size
                y1 = i * self.cell_size
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size

                # Alternating colors
                color = "#F0F0F0" if (i + j) % 2 == 0 else "#B8B8B8"
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="#999")

        # Draw queens
        if queens_pos:
            for row, col in enumerate(queens_pos):
                self.draw_queen(row, col)

    def draw_queen(self, row, col):
        """Draw a queen on the board"""
        x = col * self.cell_size + self.cell_size // 2
        y = row * self.cell_size + self.cell_size // 2

        # Draw queen symbol
        self.canvas.create_text(x, y, text="♛", font=("Arial", int(self.cell_size * 0.6), "bold"),
                               fill=self.colors['purple'])

        # Draw circle around queen
        radius = self.cell_size // 3
        self.canvas.create_oval(x - radius, y - radius, x + radius, y + radius,
                               outline=self.colors['purple'], width=2)

    def solve_nqueens(self):
        """Solve N-Queens problem"""
        self.n = self.size_var.get()
        algorithm = self.algorithm_var.get()

        self.update_stats_display(f"Solving {self.n}-Queens with {algorithm.upper()}...")

        # Solve in thread
        thread = threading.Thread(target=self._solve_thread, args=(algorithm,))
        thread.daemon = True
        thread.start()

    def _solve_thread(self, algorithm):
        """Solve N-Queens in background thread"""
        from core.puzzles.nqueens import NQueens

        nqueens = NQueens(self.n)

        if algorithm == "backtrack":
            result = nqueens.solve_backtracking()
        else:
            result = nqueens.solve(algorithm)

        if result.success:
            self.solution = result.path[-1].queens if result.path else None
            self.parent.after(0, lambda: self.show_solution(result))
        else:
            self.parent.after(0, lambda: self.update_stats_display("No solution found!"))

    def show_solution(self, result):
        """Display the solution"""
        if self.solution:
            self.draw_board(self.solution)
            self.update_stats_display("✅ Solution Found!", result, final=True)

    def clear_board(self):
        """Clear the board"""
        self.solution = None
        self.draw_board()
        self.update_stats_display("Board cleared. Ready to solve!")

    def update_stats_display(self, message, result=None, final=False):
        """Update statistics display"""
        for widget in self.stats_frame.winfo_children():
            widget.destroy()

        # Title
        tk.Label(self.stats_frame, text="📊 Statistics",
                font=("Arial", 14, "bold"), bg=self.colors['white'],
                fg=self.colors['dark']).pack(pady=(0, 15))

        # Message
        color = self.colors['success'] if final else self.colors['dark']
        tk.Label(self.stats_frame, text=message,
                font=("Arial", 11), bg=self.colors['white'],
                fg=color).pack(pady=5)

        if result:
            stats_text = f"""
Algorithm: {self.algorithm_var.get().upper()}
Board Size: {self.n}×{self.n}

Nodes Explored: {getattr(result, 'nodes_explored', 'N/A')}
Solution Steps: {len(result.path) if result.path else 0}
Time: {getattr(result, 'execution_time', 0):.4f}s
            """

            if final and self.solution:
                stats_text += f"\n\n✅ All {self.n} queens placed!\nNo conflicts found."

            tk.Label(self.stats_frame, text=stats_text,
                    font=("Courier", 10), bg=self.colors['white'],
                    fg="#333", justify=tk.LEFT).pack(pady=10)


# Import ttk at module level
from tkinter import ttk
