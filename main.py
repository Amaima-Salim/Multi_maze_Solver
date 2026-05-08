#!/usr/bin/env python3
"""
🧩 Multi-Puzzle AI Solver
BS Computer Science - 5th Semester AI Project

Demonstrates classical search algorithms:
- A* Search
- Breadth-First Search (BFS)
- Depth-First Search (DFS)
- Greedy Best-First Search

Solves multiple puzzles:
- 8-Puzzle (Sliding Tile Puzzle)
- Maze Pathfinding
- N-Queens Problem

Author: BS CS 5th Semester Student
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

def main():
    """Run the Multi-Puzzle AI Solver"""
    print("\n" + "=" * 60)
    print("🧩 MULTI-PUZZLE AI SOLVER")
    print("=" * 60)
    print("\nBS Computer Science - 5th Semester")
    print("Artificial Intelligence Project")
    print("\nAlgorithms Implemented:")
    print("  ✓ A* Search Algorithm")
    print("  ✓ Breadth-First Search (BFS)")
    print("  ✓ Depth-First Search (DFS)")
    print("  ✓ Greedy Best-First Search")
    print("\nPuzzles Available:")
    print("  ✓ Sliding Puzzle (8-Puzzle & 15-Puzzle)")
    print("  ✓ Maze Solver (Pathfinding)")
    print("  ✓ N-Queens Problem")
    print("  ✓ Sudoku (4×4 Grid)")
    print("\n" + "=" * 60)
    print("\nLaunching GUI...")
    print("Please wait...\n")

    try:
        from gui.main_window import main as gui_main
        gui_main()
    except Exception as e:
        print(f"\n❌ Error starting GUI: {e}")
        print("\nTroubleshooting:")
        print("  1. Make sure Python 3 is installed")
        print("  2. Make sure tkinter is available")
        print("  3. Try running: python3 -m tkinter")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
