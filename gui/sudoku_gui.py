"""
Sudoku Solver GUI - Beautiful 4x4 Sudoku
"""

import tkinter as tk
import threading


class SudokuGUI:
    """GUI for 4x4 Sudoku solver"""

    def __init__(self, parent, stats_frame, colors):
        self.parent = parent
        self.stats_frame = stats_frame
        self.colors = colors

        self.size = 4
        self.cell_size = 70
        self.cells = [[None for _ in range(4)] for _ in range(4)]
        self.original_board = None
        self.solution = None

        self.setup_ui()

    def setup_ui(self):
        """Setup Sudoku interface"""
        # Title
        title_frame = tk.Frame(self.parent, bg=self.colors['white'])
        title_frame.pack(pady=20)

        tk.Label(title_frame, text="🧮 4×4 Sudoku Solver",
                font=("Arial", 24, "bold"), bg=self.colors['white'],
                fg=self.colors['dark']).pack()

        tk.Label(title_frame, text="Fill grid with 1-4 (no repeats in row/column/box)",
                font=("Arial", 11), bg=self.colors['white'],
                fg="#666").pack()

        # Sudoku board
        board_frame = tk.Frame(self.parent, bg=self.colors['white'])
        board_frame.pack(pady=20)

        self.board_canvas = tk.Canvas(board_frame, width=300, height=300,
                                     bg='#fff', highlightthickness=2,
                                     highlightbackground=self.colors['primary'])
        self.board_canvas.pack()

        # Difficulty selector
        diff_frame = tk.Frame(self.parent, bg=self.colors['white'])
        diff_frame.pack(pady=10)

        tk.Label(diff_frame, text="Difficulty:",
                font=("Arial", 12, "bold"), bg=self.colors['white'],
                fg=self.colors['dark']).pack(side=tk.LEFT, padx=10)

        self.difficulty_var = tk.StringVar(value="easy")
        difficulties = [("Easy", "easy"), ("Medium", "medium"), ("Hard", "hard")]

        for text, value in difficulties:
            rb = tk.Radiobutton(diff_frame, text=text, variable=self.difficulty_var,
                               value=value, font=("Arial", 11),
                               bg=self.colors['white'], fg=self.colors['dark'],
                               activebackground=self.colors['white'])
            rb.pack(side=tk.LEFT, padx=10)

        # Algorithm selector
        algo_frame = tk.Frame(self.parent, bg=self.colors['white'])
        algo_frame.pack(pady=10)

        tk.Label(algo_frame, text="Select Algorithm:",
                font=("Arial", 11, "bold"), bg=self.colors['white'],
                fg=self.colors['dark']).grid(row=0, column=0, columnspan=3, pady=3)

        self.algorithm_var = tk.StringVar(value="backtracking")
        algorithms = [
            ("BFS", "bfs"),
            ("DFS", "dfs"),
            ("Backtracking", "backtracking")
        ]

        for i, (name, value) in enumerate(algorithms):
            rb = tk.Radiobutton(algo_frame, text=name, variable=self.algorithm_var,
                               value=value, font=("Arial", 11), bg=self.colors['white'],
                               fg=self.colors['dark'],
                               activebackground=self.colors['white'])
            rb.grid(row=1, column=i, padx=15)

        # Control buttons
        btn_frame = tk.Frame(self.parent, bg=self.colors['white'])
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="🎲 New Puzzle", command=self.generate_puzzle,
                 font=("Arial", 11, "bold"), bg=self.colors['info'], fg="white",
                 padx=20, pady=10, relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=5)

        tk.Button(btn_frame, text="▶️ Solve", command=self.solve_sudoku,
                 font=("Arial", 11, "bold"), bg=self.colors['success'], fg="white",
                 padx=30, pady=10, relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=5)

        tk.Button(btn_frame, text="🔄 Clear", command=self.clear_board,
                 font=("Arial", 11, "bold"), bg=self.colors['danger'], fg="white",
                 padx=20, pady=10, relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=5)

        # Generate initial puzzle
        self.generate_puzzle()

    def draw_board(self, board=None, solution_board=None):
        """Draw the Sudoku board"""
        self.board_canvas.delete("all")

        if board is None:
            board = [[0 for _ in range(4)] for _ in range(4)]

        # Draw grid
        for i in range(5):
            width = 3 if i % 2 == 0 else 1
            # Vertical lines
            self.board_canvas.create_line(i * self.cell_size, 0,
                                         i * self.cell_size, 4 * self.cell_size,
                                         width=width, fill=self.colors['dark'])
            # Horizontal lines
            self.board_canvas.create_line(0, i * self.cell_size,
                                         4 * self.cell_size, i * self.cell_size,
                                         width=width, fill=self.colors['dark'])

        # Draw numbers
        for i in range(4):
            for j in range(4):
                x = j * self.cell_size + self.cell_size // 2
                y = i * self.cell_size + self.cell_size // 2

                value = board[i][j]
                if value != 0:
                    # Check if it's an original number or solution
                    if self.original_board and self.original_board[i][j] != 0:
                        # Original number - dark blue, bold
                        color = "#0D47A1"
                        font = ("Arial", 24, "bold")
                    elif solution_board and solution_board[i][j] != 0:
                        # Solution number - green
                        color = "#4CAF50"
                        font = ("Arial", 22, "bold")
                    else:
                        color = "#2196F3"
                        font = ("Arial", 22)

                    self.board_canvas.create_text(x, y, text=str(value),
                                                 font=font, fill=color)

    def generate_puzzle(self):
        """Generate new Sudoku puzzle"""
        from core.puzzles.sudoku import Sudoku

        difficulty = self.difficulty_var.get()
        sudoku = Sudoku(size=4)
        puzzle = sudoku.create_puzzle(difficulty)

        self.original_board = [row[:] for row in puzzle]
        self.solution = None
        self.draw_board(puzzle)

        self.update_stats_display(f"{difficulty.capitalize()} puzzle generated! Ready to solve.")

    def solve_sudoku(self):
        """Solve the Sudoku puzzle"""
        self.update_stats_display("Solving Sudoku...")

        # Solve in thread
        thread = threading.Thread(target=self._solve_thread)
        thread.daemon = True
        thread.start()

    def _solve_thread(self):
        """Solve Sudoku in background thread"""
        from core.puzzles.sudoku import Sudoku

        sudoku = Sudoku(size=4)
        algorithm = self.algorithm_var.get()
        result = sudoku.solve(self.original_board, algorithm)

        if result.success:
            # For BFS/DFS, solution is last state in path
            # For backtracking, there's only one state
            solution_state = result.path[-1] if result.path else result.path[0]
            self.solution = solution_state.board
            self.parent.after(0, lambda: self.show_solution(result))
        else:
            self.parent.after(0, lambda: self.update_stats_display("No solution found!"))

    def show_solution(self, result):
        """Display the solution"""
        if self.solution:
            self.draw_board(self.solution, self.solution)
            self.update_stats_display("✅ Sudoku Solved!", result, final=True)

    def clear_board(self):
        """Clear the board"""
        self.original_board = [[0 for _ in range(4)] for _ in range(4)]
        self.solution = None
        self.draw_board()
        self.update_stats_display("Board cleared.")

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
                font=("Arial", 11, "bold"), bg=self.colors['white'],
                fg=color).pack(pady=5)

        if result and final:
            stats_text = f"""
Algorithm: {self.algorithm_var.get().upper()}
Board Size: 4×4

Nodes Explored: {getattr(result, 'nodes_explored', 'N/A')}
Time: {getattr(result, 'execution_time', 0):.4f}s
Difficulty: {self.difficulty_var.get().capitalize()}

✅ All cells filled correctly!
No conflicts in rows, columns, or boxes.
            """

            tk.Label(self.stats_frame, text=stats_text,
                    font=("Courier", 10), bg=self.colors['white'],
                    fg="#333", justify=tk.LEFT).pack(pady=10)
