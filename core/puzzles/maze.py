"""
Maze Solving Problem
Find path from start to goal in a grid maze
"""

import random


class MazeState:
    """Represents a position in the maze"""

    def __init__(self, row, col):
        self.row = row
        self.col = col

    def __str__(self):
        return f"({self.row},{self.col})"

    def __lt__(self, other):
        return (self.row, self.col) < (other.row, other.col)

    def __eq__(self, other):
        return self.row == other.row and self.col == other.col


class Maze:
    """Maze environment and solver"""

    def __init__(self, width=20, height=15):
        self.width = width
        self.height = height
        self.grid = [[0 for _ in range(width)] for _ in range(height)]
        # 0 = path, 1 = wall, 2 = start, 3 = goal
        self.start = None
        self.goal = None

    def generate_random_maze(self, wall_probability=0.3):
        """Generate random maze with walls"""
        # Clear grid
        self.grid = [[0 for _ in range(self.width)] for _ in range(self.height)]

        # Set start and goal positions first
        self.start = MazeState(0, 0)
        self.goal = MazeState(self.height - 1, self.width - 1)

        # Add random walls (but not on start/goal)
        for i in range(self.height):
            for j in range(self.width):
                # Skip start and goal positions
                if (i == self.start.row and j == self.start.col):
                    continue
                if (i == self.goal.row and j == self.goal.col):
                    continue

                if random.random() < wall_probability:
                    self.grid[i][j] = 1

        # Mark start and goal with special values
        self.grid[self.start.row][self.start.col] = 2  # Start
        self.grid[self.goal.row][self.goal.col] = 3    # Goal

        # Clear a path around start and goal to ensure they're accessible
        self._clear_around(self.start.row, self.start.col)
        self._clear_around(self.goal.row, self.goal.col)

    def _clear_around(self, row, col):
        """Clear cells around a position to ensure accessibility"""
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                r, c = row + dr, col + dc
                if (0 <= r < self.height and 0 <= c < self.width and
                    self.grid[r][c] == 1):  # Only clear walls
                    # 50% chance to clear (not too much)
                    if random.random() < 0.5:
                        self.grid[r][c] = 0

    def set_custom_maze(self, grid, start, goal):
        """Set custom maze configuration"""
        self.grid = grid
        self.height = len(grid)
        self.width = len(grid[0]) if grid else 0
        self.start = start
        self.goal = goal

    def is_valid_position(self, row, col):
        """Check if position is valid (within bounds and not a wall)"""
        return (0 <= row < self.height and
                0 <= col < self.width and
                self.grid[row][col] != 1)

    def get_neighbors(self, state):
        """Get valid neighboring positions"""
        neighbors = []
        # 4-directional movement: up, down, left, right
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

        for dr, dc in directions:
            new_row = state.row + dr
            new_col = state.col + dc

            if self.is_valid_position(new_row, new_col):
                neighbors.append(MazeState(new_row, new_col))

        return neighbors

    def manhattan_distance(self, state):
        """Manhattan distance heuristic from state to goal"""
        return abs(state.row - self.goal.row) + abs(state.col - self.goal.col)

    def euclidean_distance(self, state):
        """Euclidean distance heuristic from state to goal"""
        return ((state.row - self.goal.row) ** 2 +
                (state.col - self.goal.col) ** 2) ** 0.5

    def solve(self, algorithm='astar'):
        """
        Solve maze using specified algorithm

        Args:
            algorithm: 'astar', 'bfs', 'dfs', or 'greedy'
        """
        from core.algorithms.search import SearchAlgorithms

        # Define helper functions
        def goal_test(state):
            return state == self.goal

        def get_neighbors(state):
            return self.get_neighbors(state)

        def heuristic(state):
            return self.manhattan_distance(state)

        # Run selected algorithm
        if algorithm == 'bfs':
            return SearchAlgorithms.bfs(self.start, goal_test, get_neighbors)
        elif algorithm == 'dfs':
            return SearchAlgorithms.dfs(self.start, goal_test, get_neighbors, max_depth=100)
        elif algorithm == 'greedy':
            return SearchAlgorithms.greedy(self.start, goal_test, get_neighbors, heuristic)
        elif algorithm == 'astar':
            return SearchAlgorithms.astar(self.start, goal_test, get_neighbors, heuristic)
        else:
            raise ValueError(f"Unknown algorithm: {algorithm}")

    def create_simple_maze(self):
        """Create a simple predefined maze for testing"""
        simple = [
            [2, 0, 0, 1, 0, 0, 0, 0, 0, 0],
            [0, 1, 0, 1, 0, 1, 1, 1, 1, 0],
            [0, 1, 0, 0, 0, 0, 0, 0, 1, 0],
            [0, 0, 0, 1, 1, 1, 1, 0, 1, 0],
            [1, 1, 0, 0, 0, 0, 0, 0, 0, 0],
            [0, 0, 0, 1, 1, 1, 1, 1, 1, 0],
            [0, 1, 0, 0, 0, 0, 0, 0, 0, 0],
            [0, 1, 1, 1, 1, 1, 1, 1, 1, 3]
        ]
        self.grid = simple
        self.height = len(simple)
        self.width = len(simple[0])
        self.start = MazeState(0, 0)
        self.goal = MazeState(7, 9)
