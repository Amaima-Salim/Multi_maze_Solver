"""
Beautiful GUI for Multi-Puzzle AI Solver
Modern, colorful, and user-friendly interface
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading


class ModernButton(tk.Canvas):
    """Custom modern button with gradient effect"""

    def __init__(self, parent, text, command, color="#4CAF50", width=200, height=40):
        super().__init__(parent, width=width, height=height, highlightthickness=0, bg=parent['bg'])
        self.command = command
        self.color = color
        self.text = text

        # Draw button
        self.draw_button()

        # Bind events
        self.bind("<Button-1>", self.on_click)
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)

    def draw_button(self, hover=False):
        self.delete("all")
        color = self.lighter_color(self.color) if hover else self.color

        # Rounded rectangle
        self.create_rounded_rect(2, 2, self.winfo_reqwidth() - 2,
                                self.winfo_reqheight() - 2, 10, fill=color, outline="")

        # Text
        self.create_text(self.winfo_reqwidth() // 2, self.winfo_reqheight() // 2,
                        text=self.text, fill="white", font=("Arial", 11, "bold"))

    def create_rounded_rect(self, x1, y1, x2, y2, radius, **kwargs):
        points = [x1 + radius, y1, x1 + radius, y1, x2 - radius, y1, x2 - radius, y1,
                 x2, y1, x2, y1 + radius, x2, y1 + radius, x2, y2 - radius,
                 x2, y2 - radius, x2, y2, x2 - radius, y2, x2 - radius, y2,
                 x1 + radius, y2, x1 + radius, y2, x1, y2, x1, y2 - radius,
                 x1, y2 - radius, x1, y1 + radius, x1, y1 + radius, x1, y1]
        return self.create_polygon(points, smooth=True, **kwargs)

    def lighter_color(self, hex_color):
        """Make color lighter for hover effect"""
        rgb = tuple(int(hex_color.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))
        rgb = tuple(min(255, int(c * 1.2)) for c in rgb)
        return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"

    def on_click(self, event):
        if self.command:
            self.command()

    def on_enter(self, event):
        self.draw_button(hover=True)

    def on_leave(self, event):
        self.draw_button(hover=False)


class MultiPuzzleSolver:
    """Main application window"""

    def __init__(self, root):
        self.root = root
        self.root.title("🧩 AI Multi-Puzzle Solver")
        self.root.geometry("1400x850")
        self.root.configure(bg="#f5f5f5")

        # Color scheme
        self.colors = {
            'primary': '#2196F3',
            'success': '#4CAF50',
            'danger': '#F44336',
            'warning': '#FF9800',
            'info': '#00BCD4',
            'dark': '#263238',
            'light': '#f5f5f5',
            'white': '#ffffff',
            'purple': '#9C27B0'
        }

        # Current puzzle
        self.current_puzzle = None
        self.is_solving = False

        self.setup_ui()

    def setup_ui(self):
        """Setup the main user interface"""
        # Header
        header = tk.Frame(self.root, bg=self.colors['primary'], height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        title = tk.Label(header, text="🧩 AI Multi-Puzzle Solver",
                        font=("Arial", 28, "bold"), bg=self.colors['primary'],
                        fg="white")
        title.pack(pady=20)

        subtitle = tk.Label(header, text="Solve 4 Puzzles Using Classical AI Search Algorithms",
                           font=("Arial", 12), bg=self.colors['primary'], fg="white")
        subtitle.pack()

        # Main content
        content = tk.Frame(self.root, bg=self.colors['light'])
        content.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Left panel - Puzzle selection
        left_panel = tk.Frame(content, bg=self.colors['white'], relief=tk.RAISED, bd=1)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10), ipadx=20, ipady=20)

        tk.Label(left_panel, text="Select Puzzle", font=("Arial", 16, "bold"),
                bg=self.colors['white'], fg=self.colors['dark']).pack(pady=(0, 20))

        # Puzzle buttons
        puzzles = [
            ("Sliding Puzzle", self.colors['success'], self.open_puzzle8),
            ("Maze Solver", self.colors['primary'], self.open_maze),
            ("N-Queens", self.colors['purple'], self.open_nqueens),
            ("Sudoku 4×4", self.colors['warning'], self.open_sudoku)
        ]

        for name, color, command in puzzles:
            btn = ModernButton(left_panel, name, command, color=color, width=220, height=50)
            btn.pack(pady=10)

        # Center panel - Visualization area
        self.center_panel = tk.Frame(content, bg=self.colors['white'], relief=tk.RAISED, bd=1)
        self.center_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        # Welcome message
        welcome_frame = tk.Frame(self.center_panel, bg=self.colors['white'])
        welcome_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        tk.Label(welcome_frame, text="👋 Welcome!",
                font=("Arial", 32, "bold"), bg=self.colors['white'],
                fg=self.colors['dark']).pack()

        tk.Label(welcome_frame, text="Select a puzzle from the left panel to start",
                font=("Arial", 14), bg=self.colors['white'],
                fg="#666").pack(pady=10)

        # Right panel - Stats and controls
        right_panel = tk.Frame(content, bg=self.colors['white'], relief=tk.RAISED, bd=1, width=300)
        right_panel.pack(side=tk.LEFT, fill=tk.Y, ipadx=15, ipady=15)
        right_panel.pack_propagate(False)

        tk.Label(right_panel, text="Statistics & Control",
                font=("Arial", 14, "bold"), bg=self.colors['white'],
                fg=self.colors['dark']).pack(pady=(0, 15))

        self.stats_frame = tk.Frame(right_panel, bg=self.colors['white'])
        self.stats_frame.pack(fill=tk.BOTH, expand=True)

        # Initial stats
        self.create_stats_display()

    def create_stats_display(self):
        """Create statistics display area"""
        for widget in self.stats_frame.winfo_children():
            widget.destroy()

        info = tk.Label(self.stats_frame,
                       text="No puzzle solved yet.\n\nSelect a puzzle and\nchoose an algorithm\nto see statistics here.",
                       font=("Arial", 11), bg=self.colors['white'],
                       fg="#666", justify=tk.LEFT)
        info.pack(pady=20)

    def clear_center_panel(self):
        """Clear the center visualization panel"""
        for widget in self.center_panel.winfo_children():
            widget.destroy()

    def open_puzzle8(self):
        """Open 8-Puzzle solver"""
        from gui.puzzle8_gui import Puzzle8GUI
        self.clear_center_panel()
        Puzzle8GUI(self.center_panel, self.stats_frame, self.colors)

    def open_maze(self):
        """Open Maze solver"""
        from gui.maze_gui import MazeGUI
        self.clear_center_panel()
        MazeGUI(self.center_panel, self.stats_frame, self.colors)

    def open_nqueens(self):
        """Open N-Queens solver"""
        from gui.nqueens_gui import NQueensGUI
        self.clear_center_panel()
        NQueensGUI(self.center_panel, self.stats_frame, self.colors)

    def open_sudoku(self):
        """Open Sudoku solver"""
        from gui.sudoku_gui import SudokuGUI
        self.clear_center_panel()
        SudokuGUI(self.center_panel, self.stats_frame, self.colors)


def main():
    """Run the application"""
    root = tk.Tk()
    app = MultiPuzzleSolver(root)
    root.mainloop()


if __name__ == "__main__":
    main()
