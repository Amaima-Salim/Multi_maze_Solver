"""
N-Queens Problem
Place N queens on NxN board so no queen attacks another
"""


class NQueensState:
    """Represents a state in N-Queens problem"""

    def __init__(self, n, queens=None):
        """
        queens: list where queens[i] = column position of queen in row i
        Example: [1, 3, 0, 2] means queens at (0,1), (1,3), (2,0), (3,2)
        """
        self.n = n
        self.queens = queens if queens is not None else []

    def __str__(self):
        return str(self.queens)

    def __lt__(self, other):
        return str(self.queens) < str(other.queens)

    def is_complete(self):
        """Check if all queens are placed"""
        return len(self.queens) == self.n

    def is_safe(self, row, col):
        """Check if placing queen at (row, col) is safe"""
        for r in range(len(self.queens)):
            c = self.queens[r]

            # Check same column
            if c == col:
                return False

            # Check diagonals
            if abs(r - row) == abs(c - col):
                return False

        return True

    def get_neighbors(self):
        """Get all valid next states (add one queen)"""
        if self.is_complete():
            return []

        neighbors = []
        next_row = len(self.queens)

        for col in range(self.n):
            if self.is_safe(next_row, col):
                new_queens = self.queens + [col]
                neighbors.append(NQueensState(self.n, new_queens))

        return neighbors

    def count_conflicts(self):
        """Count number of queen conflicts (for heuristic)"""
        conflicts = 0
        for i in range(len(self.queens)):
            for j in range(i + 1, len(self.queens)):
                # Same column
                if self.queens[i] == self.queens[j]:
                    conflicts += 1
                # Same diagonal
                elif abs(i - j) == abs(self.queens[i] - self.queens[j]):
                    conflicts += 1
        return conflicts

    def get_board(self):
        """Get 2D board representation"""
        board = [[0 for _ in range(self.n)] for _ in range(self.n)]
        for row, col in enumerate(self.queens):
            board[row][col] = 1
        return board


class NQueens:
    """N-Queens solver"""

    def __init__(self, n=8):
        self.n = n

    def solve(self, algorithm='bfs'):
        """
        Solve N-Queens using specified algorithm

        Args:
            algorithm: 'bfs' or 'dfs' (A* and Greedy work but are slower for this problem)
        """
        from core.algorithms.search import SearchAlgorithms

        start = NQueensState(self.n)

        # Define helper functions
        def goal_test(state):
            return state.is_complete()

        def get_neighbors(state):
            return state.get_neighbors()

        def heuristic(state):
            # Heuristic: remaining queens to place + conflicts
            remaining = self.n - len(state.queens)
            conflicts = state.count_conflicts()
            return remaining + conflicts

        # Run selected algorithm
        if algorithm == 'bfs':
            return SearchAlgorithms.bfs(start, goal_test, get_neighbors)
        elif algorithm == 'dfs':
            return SearchAlgorithms.dfs(start, goal_test, get_neighbors, max_depth=self.n)
        elif algorithm == 'greedy':
            return SearchAlgorithms.greedy(start, goal_test, get_neighbors, heuristic)
        elif algorithm == 'astar':
            return SearchAlgorithms.astar(start, goal_test, get_neighbors, heuristic)
        else:
            raise ValueError(f"Unknown algorithm: {algorithm}")

    def solve_backtracking(self):
        """Solve using simple backtracking (fast for demo)"""
        def backtrack(state):
            if state.is_complete():
                return state

            for neighbor in state.get_neighbors():
                result = backtrack(neighbor)
                if result is not None:
                    return result

            return None

        start = NQueensState(self.n)
        solution = backtrack(start)

        # Create result object
        from core.algorithms.search import SearchResult
        result = SearchResult()
        if solution:
            result.success = True
            result.path = [solution]
        return result
