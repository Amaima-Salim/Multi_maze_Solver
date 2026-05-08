"""
N-Puzzle Problem (supports 8-puzzle and 15-puzzle)
Generic sliding puzzle solver for 3x3 and 4x4 grids
"""

import copy


class PuzzleNState:
    """Represents a state of the N-puzzle"""

    def __init__(self, board, size=3):
        """
        board: 2D list (size x size) with numbers 0 to (size^2-1), where 0 is the empty space
        size: 3 for 8-puzzle, 4 for 15-puzzle
        """
        self.board = board
        self.size = size
        self.blank_pos = self._find_blank()

    def _find_blank(self):
        """Find position of blank (0) tile"""
        for i in range(self.size):
            for j in range(self.size):
                if self.board[i][j] == 0:
                    return (i, j)
        return None

    def __str__(self):
        """String representation for hashing"""
        return str(self.board)

    def __lt__(self, other):
        """For priority queue comparison"""
        return str(self.board) < str(other.board)

    def get_neighbors(self):
        """Get all possible next states (move blank tile)"""
        neighbors = []
        i, j = self.blank_pos
        moves = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # Up, Down, Left, Right

        for di, dj in moves:
            ni, nj = i + di, j + dj
            if 0 <= ni < self.size and 0 <= nj < self.size:
                # Create new state with swapped tiles
                new_board = copy.deepcopy(self.board)
                new_board[i][j], new_board[ni][nj] = new_board[ni][nj], new_board[i][j]
                neighbors.append(PuzzleNState(new_board, self.size))

        return neighbors

    def is_goal(self, goal_board=None):
        """Check if this is the goal state"""
        if goal_board is None:
            goal_board = self._create_goal()
        return self.board == goal_board

    def _create_goal(self):
        """Create goal state for this puzzle size"""
        goal = [[i * self.size + j + 1 if (i * self.size + j + 1) < self.size * self.size
                else 0 for j in range(self.size)] for i in range(self.size)]
        return goal

    def manhattan_distance(self, goal_board=None):
        """
        Manhattan Distance Heuristic
        Sum of distances each tile is from its goal position
        """
        if goal_board is None:
            goal_board = self._create_goal()

        distance = 0
        for i in range(self.size):
            for j in range(self.size):
                tile = self.board[i][j]
                if tile != 0:  # Don't count blank
                    # Find goal position
                    for gi in range(self.size):
                        for gj in range(self.size):
                            if goal_board[gi][gj] == tile:
                                distance += abs(i - gi) + abs(j - gj)
        return distance

    def misplaced_tiles(self, goal_board=None):
        """
        Misplaced Tiles Heuristic
        Count tiles not in goal position
        """
        if goal_board is None:
            goal_board = self._create_goal()

        count = 0
        for i in range(self.size):
            for j in range(self.size):
                if self.board[i][j] != 0 and self.board[i][j] != goal_board[i][j]:
                    count += 1
        return count


class PuzzleN:
    """N-Puzzle solver (works for 8-puzzle and 15-puzzle)"""

    def __init__(self, size=3):
        self.size = size
        self.goal_state = self._create_goal()

    def _create_goal(self):
        """Create goal state"""
        goal = [[i * self.size + j + 1 if (i * self.size + j + 1) < self.size * self.size
                else 0 for j in range(self.size)] for i in range(self.size)]
        return goal

    def solve(self, initial_board, algorithm='astar'):
        """
        Solve N-puzzle using specified algorithm

        Args:
            initial_board: 2D list representing initial state
            algorithm: 'astar', 'bfs', 'dfs', or 'greedy'
        """
        from core.algorithms.search import SearchAlgorithms

        start = PuzzleNState(initial_board, self.size)

        # Define helper functions
        def goal_test(state):
            return state.is_goal(self.goal_state)

        def get_neighbors(state):
            return state.get_neighbors()

        def heuristic(state):
            return state.manhattan_distance(self.goal_state)

        # Run selected algorithm
        max_depth = 25 if self.size == 3 else 30
        if algorithm == 'bfs':
            return SearchAlgorithms.bfs(start, goal_test, get_neighbors)
        elif algorithm == 'dfs':
            return SearchAlgorithms.dfs(start, goal_test, get_neighbors, max_depth=max_depth)
        elif algorithm == 'greedy':
            return SearchAlgorithms.greedy(start, goal_test, get_neighbors, heuristic)
        elif algorithm == 'astar':
            return SearchAlgorithms.astar(start, goal_test, get_neighbors, heuristic)
        else:
            raise ValueError(f"Unknown algorithm: {algorithm}")

    def get_random_puzzle(self, moves=20):
        """Generate solvable random puzzle by shuffling from goal"""
        import random
        state = PuzzleNState(copy.deepcopy(self.goal_state), self.size)

        for _ in range(moves):
            neighbors = state.get_neighbors()
            state = random.choice(neighbors)

        return state.board

    @staticmethod
    def is_solvable(board, size):
        """Check if puzzle is solvable using inversion count"""
        flat = [tile for row in board for tile in row if tile != 0]
        inversions = 0

        for i in range(len(flat)):
            for j in range(i + 1, len(flat)):
                if flat[i] > flat[j]:
                    inversions += 1

        # For odd-sized grid (3x3), solvable if inversions is even
        if size % 2 == 1:
            return inversions % 2 == 0

        # For even-sized grid (4x4), more complex check needed
        # Find blank row from bottom
        blank_row = 0
        for i, row in enumerate(board):
            if 0 in row:
                blank_row = size - i

        # Solvable if inversions + blank_row is odd
        return (inversions + blank_row) % 2 == 1
