"""
Maze Solver GUI - Beautiful visualization with path animation
"""

import tkinter as tk
import threading


class MazeGUI:
    """GUI for Maze solver"""

    def __init__(self, parent, stats_frame, colors):
        self.parent = parent
        self.stats_frame = stats_frame
        self.colors = colors

        self.maze = None
        self.cell_size = 30
        self.canvas = None
        self.is_solving = False
        self.edit_mode = None  # None, 'start', or 'goal'

        self.setup_ui()

    def setup_ui(self):
        """Setup Maze interface"""
        # Title
        title_frame = tk.Frame(self.parent, bg=self.colors['white'])
        title_frame.pack(pady=20)

        tk.Label(title_frame, text="🌀 Maze Solver",
                font=("Arial", 24, "bold"), bg=self.colors['white'],
                fg=self.colors['dark']).pack()

        tk.Label(title_frame, text="Find the shortest path from start to goal",
                font=("Arial", 11), bg=self.colors['white'],
                fg="#666").pack()

        # Canvas for maze
        canvas_frame = tk.Frame(self.parent, bg=self.colors['white'])
        canvas_frame.pack(pady=10)

        self.canvas = tk.Canvas(canvas_frame, width=600, height=380,
                               bg="#fff", highlightthickness=1,
                               highlightbackground="#ddd")
        self.canvas.pack()

        # Legend (Color Guide - NOT buttons!)
        legend_frame = tk.Frame(self.parent, bg=self.colors['white'])
        legend_frame.pack(pady=5)

        # Legend title
        tk.Label(legend_frame, text="Color Guide:",
                font=("Arial", 10, "bold"), bg=self.colors['white'],
                fg=self.colors['dark']).pack()

        # Legend items
        legend_items_frame = tk.Frame(legend_frame, bg=self.colors['white'])
        legend_items_frame.pack()

        legends = [
            ("Start", "#4CAF50"),
            ("Goal", "#F44336"),
            ("Wall", "#37474F"),
            ("Path", "#E8E8E8"),
            ("Solution", "#2196F3")
        ]

        for text, color in legends:
            frame = tk.Frame(legend_items_frame, bg=self.colors['white'])
            frame.pack(side=tk.LEFT, padx=8)

            # Color indicator (smaller, clearly not a button)
            tk.Label(frame, width=2, height=1, bg=color,
                    relief=tk.FLAT, borderwidth=0).pack(side=tk.LEFT, padx=2)

            # Text label
            tk.Label(frame, text=text, font=("Arial", 9),
                    bg=self.colors['white'], fg="#666").pack(side=tk.LEFT, padx=2)

        # Control buttons
        controls = tk.Frame(self.parent, bg=self.colors['white'])
        controls.pack(pady=10)

        # Algorithms
        tk.Label(controls, text="Select Algorithm:",
                font=("Arial", 11, "bold"), bg=self.colors['white'],
                fg=self.colors['dark']).grid(row=0, column=0, columnspan=4, pady=5)

        self.algorithm_var = tk.StringVar(value="astar")
        algorithms = [
            ("A* Search", "astar"),
            ("BFS", "bfs"),
            ("DFS", "dfs"),
            ("Greedy", "greedy")
        ]

        for i, (name, value) in enumerate(algorithms):
            rb = tk.Radiobutton(controls, text=name, variable=self.algorithm_var,
                               value=value, font=("Arial", 11), bg=self.colors['white'],
                               fg=self.colors['dark'],
                               activebackground=self.colors['white'])
            rb.grid(row=1, column=i, padx=10)

        # Action buttons
        btn_frame = tk.Frame(self.parent, bg=self.colors['white'])
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="🎲 Random Maze", command=self.generate_maze,
                 font=("Arial", 11, "bold"), bg=self.colors['info'], fg="white",
                 padx=15, pady=10, relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=3)

        tk.Button(btn_frame, text="📍 Set Start", command=self.set_start_mode,
                 font=("Arial", 11, "bold"), bg="#9C27B0", fg="white",
                 padx=15, pady=10, relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=3)

        tk.Button(btn_frame, text="🎯 Set Goal", command=self.set_goal_mode,
                 font=("Arial", 11, "bold"), bg="#FF5722", fg="white",
                 padx=15, pady=10, relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=3)

        tk.Button(btn_frame, text="▶️ Solve", command=self.solve_maze,
                 font=("Arial", 11, "bold"), bg=self.colors['success'], fg="white",
                 padx=20, pady=10, relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=3)

        # Bind click events to canvas
        self.canvas.bind("<Button-1>", self.on_canvas_click)

        # Initialize with maze
        self.generate_maze()

    def set_start_mode(self):
        """Activate mode to set start position"""
        self.edit_mode = 'start'
        self.update_stats_display("📍 Click on maze to set START position")

    def set_goal_mode(self):
        """Activate mode to set goal position"""
        self.edit_mode = 'goal'
        self.update_stats_display("🎯 Click on maze to set GOAL position")

    def on_canvas_click(self, event):
        """Handle clicks on maze canvas"""
        if not self.maze or not self.edit_mode:
            return

        # Convert click coordinates to grid position
        col = event.x // self.cell_size
        row = event.y // self.cell_size

        # Check if click is within maze bounds
        if 0 <= row < self.maze.height and 0 <= col < self.maze.width:
            # Don't allow setting on walls
            if self.maze.grid[row][col] == 1:
                self.update_stats_display("❌ Cannot place on a wall! Click an empty cell.")
                return

            from core.puzzles.maze import MazeState

            if self.edit_mode == 'start':
                # Clear old start
                old_start = self.maze.start
                if old_start:
                    self.maze.grid[old_start.row][old_start.col] = 0

                # Set new start
                self.maze.start = MazeState(row, col)
                self.maze.grid[row][col] = 2
                self.update_stats_display(f"✅ Start set at ({row}, {col})")
                self.edit_mode = None

            elif self.edit_mode == 'goal':
                # Clear old goal
                old_goal = self.maze.goal
                if old_goal:
                    self.maze.grid[old_goal.row][old_goal.col] = 0

                # Set new goal
                self.maze.goal = MazeState(row, col)
                self.maze.grid[row][col] = 3
                self.update_stats_display(f"✅ Goal set at ({row}, {col})")
                self.edit_mode = None

            self.draw_maze()

    def generate_maze(self):
        """Generate random maze"""
        from core.puzzles.maze import Maze
        self.maze = Maze(width=20, height=15)
        self.maze.generate_random_maze(wall_probability=0.25)
        self.edit_mode = None  # Reset edit mode
        self.draw_maze()
        self.update_stats_display("Maze generated! Click 'Set Start' or 'Set Goal' to customize, or 'Solve' to find path.")

    def draw_maze(self, explored=None, path=None):
        """Draw the maze on canvas"""
        self.canvas.delete("all")

        if not self.maze:
            return

        for i in range(self.maze.height):
            for j in range(self.maze.width):
                x1 = j * self.cell_size
                y1 = i * self.cell_size
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size

                # Determine cell color
                if self.maze.grid[i][j] == 1:  # Wall
                    color = "#37474F"
                elif self.maze.grid[i][j] == 2:  # Start
                    color = "#4CAF50"
                elif self.maze.grid[i][j] == 3:  # Goal
                    color = "#F44336"
                else:  # Empty path
                    color = "#fff"

                # Check if explored
                if explored and any(s.row == i and s.col == j for s in explored):
                    color = "#E3F2FD"  # Light blue for explored

                # Check if in solution path
                if path and any(s.row == i and s.col == j for s in path):
                    color = "#2196F3"  # Blue for solution

                # Special colors for start and goal
                if i == self.maze.start.row and j == self.maze.start.col:
                    color = "#4CAF50"
                if i == self.maze.goal.row and j == self.maze.goal.col:
                    color = "#F44336"

                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color,
                                            outline="#ddd", width=1)

    def solve_maze(self):
        """Solve the maze"""
        if self.is_solving:
            return

        algorithm = self.algorithm_var.get()
        self.update_stats_display(f"Solving with {algorithm.upper()}...")

        # Solve in thread
        thread = threading.Thread(target=self._solve_thread, args=(algorithm,))
        thread.daemon = True
        thread.start()

    def _solve_thread(self, algorithm):
        """Solve maze in background thread"""
        result = self.maze.solve(algorithm)

        if result.success:
            self.parent.after(0, lambda: self.animate_solution(result))
        else:
            self.parent.after(0, lambda: self.update_stats_display("No solution found!"))

    def animate_solution(self, result):
        """Animate the maze solving process"""
        self.is_solving = True

        def show_step(index):
            if index < len(result.steps):
                # Show explored nodes
                explored = result.steps[:index + 1]
                self.draw_maze(explored=explored)

                progress = f"Exploring... {index + 1}/{len(result.steps)}"
                self.update_stats_display(progress, result, partial=True)

                self.parent.after(20, lambda: show_step(index + 1))
            else:
                # Show final path
                self.draw_maze(explored=result.steps, path=result.path)
                self.is_solving = False
                self.update_stats_display("✅ Path Found!", result, final=True)

        show_step(0)

    def update_stats_display(self, message, result=None, partial=False, final=False):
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

Nodes Explored: {result.nodes_explored}
Path Length: {len(result.path) if result.path else 0}
Time: {result.execution_time:.4f}s
Memory: {result.memory_used} states
            """

            if final and result.path:
                stats_text += f"\n✅ Solution found!"

            tk.Label(self.stats_frame, text=stats_text,
                    font=("Courier", 10), bg=self.colors['white'],
                    fg="#333", justify=tk.LEFT).pack(pady=10)
