"""
Classical AI Search Algorithms
A*, BFS, DFS, Greedy Best-First Search
"""

import heapq
from collections import deque
import time


class SearchResult:
    """Store search algorithm results"""
    def __init__(self):
        self.path = []
        self.nodes_explored = 0
        self.execution_time = 0
        self.memory_used = 0
        self.success = False
        self.steps = []  # For visualization


class SearchAlgorithms:
    """Implementation of classical search algorithms"""

    @staticmethod
    def bfs(start_state, goal_test, get_neighbors):
        """
        Breadth-First Search (BFS)
        Explores level by level - Guaranteed to find shortest path
        """
        result = SearchResult()
        start_time = time.time()

        queue = deque([(start_state, [start_state])])
        visited = {str(start_state)}

        while queue:
            current, path = queue.popleft()
            result.nodes_explored += 1
            result.steps.append(current)

            if goal_test(current):
                result.path = path
                result.success = True
                break

            for neighbor in get_neighbors(current):
                state_str = str(neighbor)
                if state_str not in visited:
                    visited.add(state_str)
                    queue.append((neighbor, path + [neighbor]))

        result.execution_time = time.time() - start_time
        result.memory_used = len(visited)
        return result

    @staticmethod
    def dfs(start_state, goal_test, get_neighbors, max_depth=50):
        """
        Depth-First Search (DFS)
        Explores deeply - Not guaranteed to find shortest path
        """
        result = SearchResult()
        start_time = time.time()

        stack = [(start_state, [start_state], 0)]
        visited = {str(start_state)}

        while stack:
            current, path, depth = stack.pop()
            result.nodes_explored += 1
            result.steps.append(current)

            if goal_test(current):
                result.path = path
                result.success = True
                break

            if depth < max_depth:
                for neighbor in get_neighbors(current):
                    state_str = str(neighbor)
                    if state_str not in visited:
                        visited.add(state_str)
                        stack.append((neighbor, path + [neighbor], depth + 1))

        result.execution_time = time.time() - start_time
        result.memory_used = len(visited)
        return result

    @staticmethod
    def greedy(start_state, goal_test, get_neighbors, heuristic):
        """
        Greedy Best-First Search
        Uses only heuristic to guide search - Fast but not optimal
        """
        result = SearchResult()
        start_time = time.time()

        # Priority queue: (heuristic, state, path)
        pq = [(heuristic(start_state), start_state, [start_state])]
        visited = {str(start_state)}

        while pq:
            _, current, path = heapq.heappop(pq)
            result.nodes_explored += 1
            result.steps.append(current)

            if goal_test(current):
                result.path = path
                result.success = True
                break

            for neighbor in get_neighbors(current):
                state_str = str(neighbor)
                if state_str not in visited:
                    visited.add(state_str)
                    h = heuristic(neighbor)
                    heapq.heappush(pq, (h, neighbor, path + [neighbor]))

        result.execution_time = time.time() - start_time
        result.memory_used = len(visited)
        return result

    @staticmethod
    def astar(start_state, goal_test, get_neighbors, heuristic):
        """
        A* Search Algorithm
        Uses g(n) + h(n) - Optimal and complete
        g(n) = cost from start, h(n) = estimated cost to goal
        """
        result = SearchResult()
        start_time = time.time()

        # Priority queue: (f_score, g_score, state, path)
        pq = [(heuristic(start_state), 0, start_state, [start_state])]
        visited = {}
        visited[str(start_state)] = 0

        while pq:
            f, g, current, path = heapq.heappop(pq)
            result.nodes_explored += 1
            result.steps.append(current)

            if goal_test(current):
                result.path = path
                result.success = True
                break

            for neighbor in get_neighbors(current):
                new_g = g + 1
                state_str = str(neighbor)

                if state_str not in visited or new_g < visited[state_str]:
                    visited[state_str] = new_g
                    h = heuristic(neighbor)
                    f = new_g + h
                    heapq.heappush(pq, (f, new_g, neighbor, path + [neighbor]))

        result.execution_time = time.time() - start_time
        result.memory_used = len(visited)
        return result
