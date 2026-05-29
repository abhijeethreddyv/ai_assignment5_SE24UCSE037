"""
test_search.py — Unit Tests for Adversarial Search Algorithms
=============================================================

Complete test suites verifying the correctness and comparative behaviour
of Minimax, Alpha-Beta, Heuristic Alpha-Beta, and Monte-Carlo Tree Search.

Key Assertions
--------------
- Alpha-Beta returns the **same optimal value** as Minimax.
- Alpha-Beta visits **fewer nodes** than Minimax.
- Heuristic Alpha-Beta returns reasonable values and runs within its
  depth limit.
- MCTS **converges toward optimal moves** given sufficient iterations.

Run
---
    python -m pytest part1_search/test_search.py -v
    # or
    python -m unittest part1_search.test_search -v
"""

import unittest
import math
from part1_search.search_algos import (
    TicTacToe,
    MinimaxSearch,
    AlphaBetaSearch,
    HeuristicAlphaBetaSearch,
    MonteCarloTreeSearch,
    heuristic_eval,
)


# ──────────────────────────────────────────────────────────────────────────────
# Helper boards
# ──────────────────────────────────────────────────────────────────────────────

def empty_board() -> TicTacToe:
    """Return a fresh empty Tic-Tac-Toe game."""
    return TicTacToe()


def x_wins_board() -> TicTacToe:
    """
    Board where X has already won (top row).
      X X X
      O O .
      . . .
    """
    return TicTacToe([1, 1, 1, -1, -1, 0, 0, 0, 0], current_player=-1)


def o_wins_board() -> TicTacToe:
    """
    Board where O has already won (left column).
      O X X
      O . .
      O . .
    """
    return TicTacToe([-1, 1, 1, -1, 0, 0, -1, 0, 0], current_player=1)


def draw_board() -> TicTacToe:
    """
    A completed board ending in a draw.
      X O X
      X X O
      O X O
    """
    return TicTacToe([1, -1, 1, 1, 1, -1, -1, 1, -1], current_player=1)


def near_end_board() -> TicTacToe:
    """
    Board with 2 empty cells, X to move — X can win immediately at index 2.
      X X .
      O O .
      . . .
    → Actually let's make a board where X wins by placing at index 2:
      X X .
      O O X
      O . .
    X to play at index 2 → top row = X X X → X wins.
    """
    return TicTacToe([1, 1, 0, -1, -1, 1, -1, 0, 0], current_player=1)


def forced_win_board() -> TicTacToe:
    """
    X to move.  X has a forced win from this position.
      X . .
      O X .
      O . .
    X plays index 8 (bottom-right) to create a double threat on the
    diagonal (0,4,8) and right column; O cannot block both.
    Minimax value: +1 for X.
    """
    return TicTacToe([1, 0, 0, -1, 1, 0, -1, 0, 0], current_player=1)


# ──────────────────────────────────────────────────────────────────────────────
# TEST SUITE 1 — TicTacToe Game Logic
# ──────────────────────────────────────────────────────────────────────────────

class TestTicTacToeLogic(unittest.TestCase):
    """Validate the game engine before trusting it for algorithm tests."""

    def test_empty_board_not_terminal(self):
        """An empty board should not be terminal."""
        game = empty_board()
        self.assertFalse(game.is_terminal())
        self.assertEqual(len(game.get_moves()), 9)

    def test_x_wins_detected(self):
        """X-win detection."""
        game = x_wins_board()
        self.assertTrue(game.is_terminal())
        self.assertEqual(game.check_winner(), 1)
        self.assertEqual(game.utility(), 1)

    def test_o_wins_detected(self):
        """O-win detection."""
        game = o_wins_board()
        self.assertTrue(game.is_terminal())
        self.assertEqual(game.check_winner(), -1)
        self.assertEqual(game.utility(), -1)

    def test_draw_detected(self):
        """Draw detection when board is full with no winner."""
        game = draw_board()
        self.assertTrue(game.is_terminal())
        self.assertIsNone(game.check_winner())
        self.assertEqual(game.utility(), 0)

    def test_make_move_creates_new_state(self):
        """make_move should not mutate the original board."""
        game = empty_board()
        new_game = game.make_move(4)
        self.assertEqual(game.board[4], 0)   # original unchanged
        self.assertEqual(new_game.board[4], 1)
        self.assertEqual(new_game.current_player, -1)


# ──────────────────────────────────────────────────────────────────────────────
# TEST SUITE 2 — Minimax Search
# ──────────────────────────────────────────────────────────────────────────────

class TestMinimaxSearch(unittest.TestCase):
    """Verify Minimax produces correct game-theoretic values."""

    def setUp(self):
        self.mm = MinimaxSearch()

    def test_empty_board_is_draw(self):
        """Optimal play from an empty board results in a draw (value 0)."""
        val, move = self.mm.search(empty_board())
        self.assertEqual(val, 0)
        self.assertIsNotNone(move)

    def test_terminal_x_wins(self):
        """Terminal X-win state returns utility +1."""
        val, move = self.mm.search(x_wins_board())
        self.assertEqual(val, 1)
        self.assertIsNone(move)

    def test_terminal_o_wins(self):
        """Terminal O-win state returns utility -1."""
        val, move = self.mm.search(o_wins_board())
        self.assertEqual(val, -1)
        self.assertIsNone(move)

    def test_terminal_draw(self):
        """Terminal draw state returns utility 0."""
        val, move = self.mm.search(draw_board())
        self.assertEqual(val, 0)
        self.assertIsNone(move)

    def test_near_end_x_wins(self):
        """X can win immediately — Minimax should find winning move."""
        game = near_end_board()
        val, move = self.mm.search(game)
        self.assertEqual(val, 1)
        self.assertEqual(move, 2)  # Top row completion

    def test_forced_win(self):
        """X has a forced win from the given board."""
        val, move = self.mm.search(forced_win_board())
        self.assertEqual(val, 1)
        self.assertIsNotNone(move)

    def test_nodes_visited_positive(self):
        """Minimax should visit at least one node."""
        self.mm.search(empty_board())
        self.assertGreater(self.mm.nodes_visited, 0)


# ──────────────────────────────────────────────────────────────────────────────
# TEST SUITE 3 — Alpha-Beta Search
# ──────────────────────────────────────────────────────────────────────────────

class TestAlphaBetaSearch(unittest.TestCase):
    """Verify Alpha-Beta returns the same values as Minimax with pruning."""

    def setUp(self):
        self.ab = AlphaBetaSearch()
        self.mm = MinimaxSearch()

    def test_empty_board_same_as_minimax(self):
        """Alpha-Beta returns the same value as Minimax from empty board."""
        mm_val, _ = self.mm.search(empty_board())
        ab_val, _ = self.ab.search(empty_board())
        self.assertEqual(ab_val, mm_val)

    def test_terminal_states(self):
        """Alpha-Beta handles all terminal states correctly."""
        for board_fn, expected in [
            (x_wins_board, 1),
            (o_wins_board, -1),
            (draw_board, 0),
        ]:
            val, _ = self.ab.search(board_fn())
            self.assertEqual(val, expected,
                             msg=f"Failed on {board_fn.__name__}")

    def test_near_end_x_wins(self):
        """Alpha-Beta finds the immediate winning move for X."""
        val, move = self.ab.search(near_end_board())
        self.assertEqual(val, 1)
        self.assertEqual(move, 2)

    def test_forced_win_same_as_minimax(self):
        """Alpha-Beta agrees with Minimax on forced-win board value."""
        mm_val, _ = self.mm.search(forced_win_board())
        ab_val, _ = self.ab.search(forced_win_board())
        self.assertEqual(ab_val, mm_val)

    def test_fewer_nodes_than_minimax(self):
        """
        **Critical Assertion**: Alpha-Beta visits strictly fewer nodes than
        vanilla Minimax while returning the identical optimal value.
        """
        mm_val, _ = self.mm.search(empty_board())
        ab_val, _ = self.ab.search(empty_board())

        self.assertEqual(ab_val, mm_val,
                         "Alpha-Beta must return the same value as Minimax")
        self.assertLess(self.ab.nodes_visited, self.mm.nodes_visited,
                        "Alpha-Beta should prune and visit fewer nodes")

    def test_pruning_ratio(self):
        """Alpha-Beta should prune at least 30 % of Minimax's node visits."""
        self.mm.search(empty_board())
        self.ab.search(empty_board())
        ratio = self.ab.nodes_visited / self.mm.nodes_visited
        self.assertLess(ratio, 0.70,
                        f"Expected >30 % pruning, got ratio {ratio:.2%}")


# ──────────────────────────────────────────────────────────────────────────────
# TEST SUITE 4 — Heuristic Alpha-Beta Search
# ──────────────────────────────────────────────────────────────────────────────

class TestHeuristicAlphaBetaSearch(unittest.TestCase):
    """Verify depth-limited Alpha-Beta with heuristic evaluation."""

    def test_full_depth_matches_exact(self):
        """
        With depth ≥ 9 (full game tree), heuristic AB should match exact
        Minimax on a near-end board.
        """
        hab = HeuristicAlphaBetaSearch(depth_limit=9)
        mm = MinimaxSearch()
        board = near_end_board()

        hab_val, hab_move = hab.search(board)
        mm_val, mm_move = mm.search(board)

        # Heuristic scales by 100 for terminal states
        self.assertEqual(hab_val, mm_val * 100.0)
        self.assertEqual(hab_move, mm_move)

    def test_depth_limited_returns_value(self):
        """Depth-limited search returns a finite heuristic value."""
        hab = HeuristicAlphaBetaSearch(depth_limit=2)
        val, move = hab.search(empty_board())
        self.assertTrue(math.isfinite(val))
        self.assertIsNotNone(move)

    def test_fewer_nodes_with_lower_depth(self):
        """Shallower depth limits should visit fewer nodes."""
        hab_shallow = HeuristicAlphaBetaSearch(depth_limit=2)
        hab_deep = HeuristicAlphaBetaSearch(depth_limit=6)

        hab_shallow.search(empty_board())
        hab_deep.search(empty_board())

        self.assertLess(hab_shallow.nodes_visited, hab_deep.nodes_visited)

    def test_heuristic_eval_terminal_states(self):
        """Heuristic function assigns large magnitude to terminal states."""
        x_eval = heuristic_eval(x_wins_board())
        o_eval = heuristic_eval(o_wins_board())
        self.assertEqual(x_eval, 100.0)
        self.assertEqual(o_eval, -100.0)

    def test_heuristic_eval_empty_board(self):
        """Heuristic on empty board should be 0 (symmetric game)."""
        val = heuristic_eval(empty_board())
        self.assertEqual(val, 0.0)

    def test_finds_immediate_win(self):
        """Even at shallow depth, should find an immediate winning move."""
        hab = HeuristicAlphaBetaSearch(depth_limit=1)
        val, move = hab.search(near_end_board())
        self.assertEqual(move, 2)  # Winning move


# ──────────────────────────────────────────────────────────────────────────────
# TEST SUITE 5 — Monte-Carlo Tree Search (MCTS)
# ──────────────────────────────────────────────────────────────────────────────

class TestMonteCarloTreeSearch(unittest.TestCase):
    """Verify MCTS convergence and correctness."""

    def test_finds_immediate_winning_move(self):
        """
        MCTS should reliably find an immediate winning move (index 2)
        on the near-end board.
        """
        mcts = MonteCarloTreeSearch(iterations=500)
        _, move = mcts.search(near_end_board())
        self.assertEqual(move, 2,
                         "MCTS should find the immediate winning move")

    def test_convergence_with_iterations(self):
        """
        With more iterations, MCTS win-rate estimate for the best move
        should be higher (or at least non-decreasing, statistically).
        We use the near-end board where X has an immediate winning move.
        """
        mcts_low = MonteCarloTreeSearch(iterations=100)
        mcts_high = MonteCarloTreeSearch(iterations=3000)

        board = near_end_board()

        wr_low, _ = mcts_low.search(board)
        wr_high, _ = mcts_high.search(board)

        # With 3000 iterations on an immediate win, win-rate should be high
        self.assertGreater(wr_high, 0.5,
                           "High-iteration MCTS should have >50% win rate "
                           "on a board with immediate winning move")

    def test_terminal_state_returns_none(self):
        """MCTS on a terminal state should return (None, None)."""
        mcts = MonteCarloTreeSearch(iterations=100)
        wr, move = mcts.search(x_wins_board())
        self.assertIsNone(wr)
        self.assertIsNone(move)

    def test_draw_board_returns_none(self):
        """MCTS on a completed draw board returns (None, None)."""
        mcts = MonteCarloTreeSearch(iterations=100)
        wr, move = mcts.search(draw_board())
        self.assertIsNone(wr)
        self.assertIsNone(move)

    def test_empty_board_returns_valid_move(self):
        """MCTS from empty board returns a valid board index."""
        mcts = MonteCarloTreeSearch(iterations=500)
        _, move = mcts.search(empty_board())
        self.assertIn(move, list(range(9)))

    def test_mcts_agrees_with_minimax_on_forced_win(self):
        """
        On a board with a forced win for X, MCTS (with enough iterations)
        should select the same winning move as Minimax.
        """
        mm = MinimaxSearch()
        mm_val, mm_move = mm.search(near_end_board())

        mcts = MonteCarloTreeSearch(iterations=2000)
        _, mcts_move = mcts.search(near_end_board())

        self.assertEqual(mcts_move, mm_move,
                         "MCTS should converge to the Minimax-optimal move")

    def test_mcts_blocks_opponent_win(self):
        """
        O to move.  X is about to win at index 8 (diagonal).
        MCTS should block at index 8.

        Board:
          X . O
          . X .
          . . .
        O must play index 8 to block X's diagonal.
        """
        board = TicTacToe([1, 0, -1, 0, 1, 0, 0, 0, 0], current_player=-1)
        mcts = MonteCarloTreeSearch(iterations=2000)
        _, move = mcts.search(board)
        self.assertEqual(move, 8,
                         "MCTS (as O) should block X's diagonal at index 8")


# ──────────────────────────────────────────────────────────────────────────────
# TEST SUITE 6 — Cross-Algorithm Comparison
# ──────────────────────────────────────────────────────────────────────────────

class TestCrossAlgorithmComparison(unittest.TestCase):
    """Compare all algorithms against each other for consistency."""

    def test_all_exact_algorithms_agree_on_empty_board(self):
        """Minimax and Alpha-Beta must agree on the empty board value."""
        mm_val, _ = MinimaxSearch().search(empty_board())
        ab_val, _ = AlphaBetaSearch().search(empty_board())
        self.assertEqual(mm_val, ab_val)

    def test_all_find_immediate_win(self):
        """All four algorithms should find the winning move at index 2."""
        board = near_end_board()

        mm_val, mm_move = MinimaxSearch().search(board)
        ab_val, ab_move = AlphaBetaSearch().search(board)
        hab_val, hab_move = HeuristicAlphaBetaSearch(depth_limit=9).search(board)
        mcts = MonteCarloTreeSearch(iterations=1000)
        _, mcts_move = mcts.search(board)

        for name, move in [("Minimax", mm_move), ("AlphaBeta", ab_move),
                           ("HeuristicAB", hab_move), ("MCTS", mcts_move)]:
            self.assertEqual(move, 2, f"{name} failed to find winning move")

    def test_pruning_effectiveness_multiple_boards(self):
        """
        Verify Alpha-Beta prunes on multiple different board states.
        """
        boards = [
            TicTacToe([1, 0, 0, 0, 0, 0, 0, 0, 0], current_player=-1),
            TicTacToe([1, 0, -1, 0, 0, 0, 0, 0, 0], current_player=1),
            TicTacToe([1, -1, 0, 0, 1, 0, 0, 0, 0], current_player=-1),
        ]
        for board in boards:
            mm = MinimaxSearch()
            ab = AlphaBetaSearch()
            mm_val, _ = mm.search(board)
            ab_val, _ = ab.search(board)
            self.assertEqual(mm_val, ab_val)
            self.assertLessEqual(ab.nodes_visited, mm.nodes_visited)


if __name__ == "__main__":
    unittest.main()
