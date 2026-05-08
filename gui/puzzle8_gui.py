"""
8-Puzzle and 15-Puzzle GUI - Beautiful visualization
"""

import tkinter as tk
from tkinter import ttk
import threading
import time


class Puzzle8GUI:
    """GUI for 8-Puzzle and 15-Puzzle solver"""

    def __init__(self, parent, stats_frame, colors):
        self.parent = parent
        self.stats_frame = stats_frame
        self.colors = colors

        self.current_state = None
        self.solution_path = []
        self.is_animating = False
        self.puzzle_size = 3  # 3x3 (8-puzzle) or 4x4 (15-puzzle)

        self.setup_ui()

    def setup_ui(self):
        """Setup Puzzle interface"""
        # Title
        title_frame = tk.Frame(self.parent, bg=self.colors['white'])
        title_frame.pack(pady=20)

        tk.Label(title_frame, text="🔢 Sliding Puzzle Solver",
                font=("Arial", 24, "bold"), bg=self.colors['white'],
                fg=self.colors['dark']).pack()

        tk.Label(title_frame, text="Arrange tiles in order",
                font=("Arial", 11), bg=self.colors['white'],
                fg="#666").pack()

        # Puzzle size selector
        size_frame = tk.Frame(self.parent, bg=self.colors['white'])
        size_frame.pack(pady=10)

        tk.Label(size_frame, text="Puzzle Size:",
                font=("Arial", 12, "bold"), bg=self.colors['white'],
                fg=self.colors['dark']).pack(side=tk.LEFT, padx=10)

        self.size_var = tk.StringVar(value="3x3")
        size_options = [
            ("8-Puzzle (3×3)", "3x3"),
            ("15-Puzzle (4×4)", "4x4")
        ]

        for text, value in size_options:
            rb = tk.Radiobutton(size_frame, text=text, variable=self.size_var,
                               value=value, font=("Arial", 11),
                               bg=self.colors['white'], fg=self.colors['dark'],
                               selectcolor=self.colors['success'],
                               activebackground=self.colors['white'],
                               command=self.change_puzzle_size)
            rb.pack(side=tk.LEFT, padx=10)

        # Puzzle display
        self.puzzle_frame = tk.Frame(self.parent, bg=self.colors['white'])
        self.puzzle_frame.pack(pady=20)

        self.tiles = [[None for _ in range(4)] for _ in range(4)]
        self.create_puzzle_grid()

        # Control buttons
        controls = tk.Frame(self.parent, bg=self.colors['white'])
        controls.pack(pady=20)

        # Algorithms
        tk.Label(controls, text="Select Algorithm:",
                font=("Arial", 12, "bold"), bg=self.colors['white'],
                fg=self.colors['dark']).grid(row=0, column=0, columnspan=4, pady=10)

        self.algorithm_var = tk.StringVar(value="astar")
        algorithms = [
            ("A* Search", "astar", self.colors['success']),
            ("BFS", "bfs", self.colors['primary']),
            ("DFS", "dfs", self.colors['danger']),
            ("Greedy", "greedy", self.colors['warning'])
        ]

        for i, (name, value, color) in enumerate(algorithms):
            rb = tk.Radiobutton(controls, text=name, variable=self.algorithm_var,
                               value=value, font=("Arial", 11), bg=self.colors['white'],
                               fg=self.colors['dark'],
                               activebackground=self.colors['white'], selectcolor=color)
            rb.grid(row=1, column=i, padx=10)

        # Action buttons
        btn_frame = tk.Frame(self.parent, bg=self.colors['white'])
        btn_frame.pack(pady=20)

        tk.Button(btn_frame, text="🎲 Random Puzzle", command=self.generate_random,
                 font=("Arial", 11, "bold"), bg=self.colors['info'], fg="white",
                 padx=20, pady=10, relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=5)

        tk.Button(btn_frame, text="▶️ Solve", command=self.solve_puzzle,
                 font=("Arial", 11, "bold"), bg=self.colors['success'], fg="white",
                 padx=30, pady=10, relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=5)

        tk.Button(btn_frame, text="🔄 Reset", command=self.reset_puzzle,
                 font=("Arial", 11, "bold"), bg=self.colors['danger'], fg="white",
                 padx=20, pady=10, relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=5)

        # Initialize with a solvable puzzle
        self.generate_random()

    def change_puzzle_size(self):
        """Change puzzle size between 3x3 and 4x4"""
        size_str = self.size_var.get()
        self.puzzle_size = int(size_str[0])  # "3x3" -> 3 or "4x4" -> 4

        # Clear and recreate grid
        for widget in self.puzzle_frame.winfo_children():
            widget.destroy()

        self.tiles = [[None for _ in range(self.puzzle_size)] for _ in range(self.puzzle_size)]
        self.create_puzzle_grid()
        self.generate_random()

    def create_puzzle_grid(self):
        """Create the puzzle grid"""
        tile_size = 70 if self.puzzle_size == 3 else 60

        for i in range(self.puzzle_size):
            for j in range(self.puzzle_size):
                canvas = tk.Canvas(self.puzzle_frame, width=tile_size, height=tile_size,
                                 bg=self.colors['light'], highlightthickness=1,
                                 highlightbackground="#ccc")
                canvas.grid(row=i, column=j, padx=2, pady=2)
                self.tiles[i][j] = canvas

    def draw_puzzle(self, board):
        """Draw the puzzle state with better colors"""
        max_num = self.puzzle_size * self.puzzle_size - 1

        # Color gradients - better visibility
        if self.puzzle_size == 3:
            colors = ['#1976D2', '#1E88E5', '#2196F3', '#42A5F5',
                     '#64B5F6', '#90CAF9', '#BBDEFB', '#E3F2FD']
        else:
            colors = ['#0D47A1', '#1565C0', '#1976D2', '#1E88E5',
                     '#2196F3', '#42A5F5', '#64B5F6', '#90CAF9',
                     '#BBDEFB', '#E3F2FD', '#F3E5F5', '#E1BEE7',
                     '#CE93D8', '#BA68C8', '#AB47BC']

        for i in range(self.puzzle_size):
            for j in range(self.puzzle_size):
                canvas = self.tiles[i][j]
                canvas.delete("all")

                num = board[i][j]
                tile_size = canvas.winfo_reqwidth()

                if num == 0:
                    # Empty tile - light gray
                    canvas.create_rectangle(2, 2, tile_size-2, tile_size-2,
                                          fill="#ECEFF1", outline="#B0BEC5", width=2)
                else:
                    # Numbered tile with gradient
                    color = colors[num - 1]

                    # Check if color is dark (needs white text)
                    text_color = "white" if num <= 8 else "#333"

                    canvas.create_rectangle(2, 2, tile_size-2, tile_size-2,
                                          fill=color, outline="white", width=3)

                    # Number
                    font_size = 24 if self.puzzle_size == 3 else 20
                    canvas.create_text(tile_size//2, tile_size//2, text=str(num),
                                     font=("Arial", font_size, "bold"), fill=text_color)

    def generate_random(self):
        """Generate random solvable puzzle"""
        from core.puzzles.puzzle_n import PuzzleN

        puzzle = PuzzleN(self.puzzle_size)
        random_board = puzzle.get_random_puzzle(moves=30)
        self.current_state = random_board
        self.draw_puzzle(random_board)

        # Update stats
        puzzle_name = "8-Puzzle" if self.puzzle_size == 3 else "15-Puzzle"
        self.update_stats_display(f"{puzzle_name} generated! Ready to solve.")

    def reset_puzzle(self):
        """Reset to goal state"""
        goal = [[i * self.puzzle_size + j + 1 if (i * self.puzzle_size + j + 1) < self.puzzle_size * self.puzzle_size
                else 0 for j in range(self.puzzle_size)] for i in range(self.puzzle_size)]
        self.current_state = goal
        self.draw_puzzle(goal)
        self.update_stats_display("Reset to goal state")

    def solve_puzzle(self):
        """Solve the puzzle using selected algorithm"""
        if self.is_animating:
            return

        algorithm = self.algorithm_var.get()
        puzzle_name = "8-Puzzle" if self.puzzle_size == 3 else "15-Puzzle"
        self.update_stats_display(f"Solving {puzzle_name} with {algorithm.upper()}...")

        # Solve in thread to keep GUI responsive
        thread = threading.Thread(target=self._solve_thread, args=(algorithm,))
        thread.daemon = True
        thread.start()

    def _solve_thread(self, algorithm):
        """Solve puzzle in background thread"""
        from core.puzzles.puzzle_n import PuzzleN

        puzzle = PuzzleN(self.puzzle_size)
        result = puzzle.solve(self.current_state, algorithm)

        if result.success:
            self.solution_path = result.path
            self.parent.after(0, lambda: self.animate_solution(result))
        else:
            self.parent.after(0, lambda: self.update_stats_display("No solution found!"))

    def animate_solution(self, result):
        """Animate the solution path"""
        self.is_animating = True

        def show_step(index):
            if index < len(self.solution_path):
                state = self.solution_path[index]
                self.draw_puzzle(state.board)

                # Update progress
                progress = f"Step {index + 1}/{len(self.solution_path)}"
                self.update_stats_display(progress, result, index)

                self.parent.after(400, lambda: show_step(index + 1))
            else:
                self.is_animating = False
                self.update_stats_display("✅ Solved!", result, final=True)

        show_step(0)

    def update_stats_display(self, message, result=None, step=0, final=False):
        """Update statistics display"""
        for widget in self.stats_frame.winfo_children():
            widget.destroy()

        # Title
        tk.Label(self.stats_frame, text="📊 Statistics",
                font=("Arial", 14, "bold"), bg=self.colors['white'],
                fg=self.colors['dark']).pack(pady=(0, 15))

        # Message
        tk.Label(self.stats_frame, text=message,
                font=("Arial", 11, "bold"), bg=self.colors['white'],
                fg=self.colors['success'] if final else self.colors['dark']).pack(pady=5)

        if result:
            # Stats
            stats_text = f"""
Algorithm: {self.algorithm_var.get().upper()}
Size: {self.puzzle_size}×{self.puzzle_size}

Nodes Explored: {result.nodes_explored}
Path Length: {len(result.path)}
Time: {result.execution_time:.3f}s
Memory: {result.memory_used} states

Current Step: {step + 1}/{len(result.path)}
            """

            tk.Label(self.stats_frame, text=stats_text,
                    font=("Courier", 10), bg=self.colors['white'],
                    fg="#333", justify=tk.LEFT).pack(pady=10)
