"""
Sudoku Solver
4x4 Sudoku (simpler version for faster solving)
"""


class SudokuState:
    """Represents a Sudoku board state"""

    def __init__(self, board, size=4):
        """
        board: 2D list (size x size) with numbers 0-size, where 0 is empty
        size: 4 for 4x4 Sudoku, 9 for standard (but we use 4 for speed)
        """
        self.board = [row[:] for row in board]  # Deep copy
        self.size = size
        self.box_size = 2  # 2x2 boxes for 4x4 sudoku

    def __str__(self):
        return str(self.board)

    def __lt__(self, other):
        return str(self.board) < str(other.board)

    def is_complete(self):
        """Check if board is completely filled"""
        for row in self.board:
            if 0 in row:
                return False
        return True

    def is_valid(self):
        """Check if current board state is valid (no conflicts)"""
        # Check rows
        for row in self.board:
            non_zero = [x for x in row if x != 0]
            if len(non_zero) != len(set(non_zero)):
                return False

        # Check columns
        for col in range(self.size):
            column = [self.board[row][col] for row in range(self.size)]
            non_zero = [x for x in column if x != 0]
            if len(non_zero) != len(set(non_zero)):
                return False

        # Check boxes
        for box_row in range(0, self.size, self.box_size):
            for box_col in range(0, self.size, self.box_size):
                box = []
                for i in range(self.box_size):
                    for j in range(self.box_size):
                        box.append(self.board[box_row + i][box_col + j])
                non_zero = [x for x in box if x != 0]
                if len(non_zero) != len(set(non_zero)):
                    return False

        return True

    def get_next_empty(self):
        """Find next empty cell (0)"""
        for i in range(self.size):
            for j in range(self.size):
                if self.board[i][j] == 0:
                    return (i, j)
        return None

    def get_possible_values(self, row, col):
        """Get possible values for a cell"""
        if self.board[row][col] != 0:
            return []

        possible = set(range(1, self.size + 1))

        # Remove row conflicts
        possible -= set(self.board[row])

        # Remove column conflicts
        possible -= set(self.board[i][col] for i in range(self.size))

        # Remove box conflicts
        box_row = (row // self.box_size) * self.box_size
        box_col = (col // self.box_size) * self.box_size
        for i in range(box_row, box_row + self.box_size):
            for j in range(box_col, box_col + self.box_size):
                possible.discard(self.board[i][j])

        return list(possible)

    def get_neighbors(self):
        """Get all valid next states (fill one empty cell)"""
        empty = self.get_next_empty()
        if not empty:
            return []

        row, col = empty
        neighbors = []

        for value in self.get_possible_values(row, col):
            new_state = SudokuState(self.board, self.size)
            new_state.board[row][col] = value
            if new_state.is_valid():
                neighbors.append(new_state)

        return neighbors

    def count_empty(self):
        """Count empty cells (for heuristic)"""
        return sum(row.count(0) for row in self.board)


class Sudoku:
    """Sudoku solver using backtracking and search algorithms"""

    def __init__(self, size=4):
        self.size = size

    def solve_backtracking(self, board):
        """Solve using simple backtracking (fastest)"""
        def backtrack(state):
            if state.is_complete():
                return state

            empty = state.get_next_empty()
            if not empty:
                return state

            row, col = empty
            for value in state.get_possible_values(row, col):
                state.board[row][col] = value
                if state.is_valid():
                    result = backtrack(state)
                    if result and result.is_complete():
                        return result
                state.board[row][col] = 0

            return None

        start = SudokuState(board, self.size)
        solution = backtrack(start)

        # Create result object
        from core.algorithms.search import SearchResult
        result = SearchResult()
        if solution:
            result.success = True
            result.path = [solution]
            result.nodes_explored = 1
            result.execution_time = 0
        return result

    def solve(self, board, algorithm='bfs'):
        """
        Solve Sudoku using search algorithm

        Args:
            board: 2D list representing initial state
            algorithm: 'bfs', 'dfs', or 'backtracking'
        """
        if algorithm == 'backtracking':
            return self.solve_backtracking(board)

        from core.algorithms.search import SearchAlgorithms

        start = SudokuState(board, self.size)

        # Define helper functions
        def goal_test(state):
            return state.is_complete() and state.is_valid()

        def get_neighbors(state):
            return state.get_neighbors()

        def heuristic(state):
            return state.count_empty()

        # Run selected algorithm
        if algorithm == 'bfs':
            return SearchAlgorithms.bfs(start, goal_test, get_neighbors)
        elif algorithm == 'dfs':
            return SearchAlgorithms.dfs(start, goal_test, get_neighbors, max_depth=self.size * self.size)
        else:
            return self.solve_backtracking(board)

    def create_puzzle(self, difficulty='easy'):
        """Create a solvable Sudoku puzzle"""
        import random

        # Try multiple times to generate a valid puzzle
        max_attempts = 10
        for attempt in range(max_attempts):
            # Start with solved board
            board = [[0 for _ in range(self.size)] for _ in range(self.size)]

            # Fill diagonal boxes (they don't conflict)
            for box in range(0, self.size, 2):
                nums = list(range(1, self.size + 1))
                random.shuffle(nums)
                idx = 0
                for i in range(box, box + 2):
                    for j in range(box, box + 2):
                        board[i][j] = nums[idx]
                        idx += 1

            # Solve to get complete board
            result = self.solve_backtracking(board)
            if result.success:
                solved = result.path[0].board

                # Remove numbers based on difficulty
                cells_to_remove = {
                    'easy': 4,
                    'medium': 6,
                    'hard': 8
                }.get(difficulty, 4)

                puzzle = [row[:] for row in solved]
                removed = 0
                while removed < cells_to_remove:
                    i = random.randint(0, self.size - 1)
                    j = random.randint(0, self.size - 1)
                    if puzzle[i][j] != 0:
                        puzzle[i][j] = 0
                        removed += 1

                return puzzle

        # Fallback: return a simple solvable puzzle
        return [
            [2, 1, 4, 3],
            [3, 4, 1, 2],
            [1, 0, 3, 4],
            [4, 3, 0, 1]
        ]
