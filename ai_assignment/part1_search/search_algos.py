"""
search_algos.py — Adversarial Search & Monte-Carlo Tree Search
==============================================================

Implements four classical game-tree search algorithms on a Tic-Tac-Toe
game interface to demonstrate correctness and comparative behaviour.

Algorithms
----------
1. Minimax Search (vanilla recursive)
2. Alpha-Beta Pruning Search
3. Heuristic Alpha-Beta Search (depth-limited with evaluation function)
4. Monte-Carlo Tree Search (UCT-based)

The Tic-Tac-Toe board is represented as a list of 9 cells where:
    1  → Maximiser (X)
   -1  → Minimiser (O)
    0  → Empty

Author : AI Assignment Codebase
"""

from __future__ import annotations

import copy
import math
import random
from typing import List, Optional, Tuple


# ──────────────────────────────────────────────────────────────────────────────
# GAME INTERFACE — Tic-Tac-Toe
# ──────────────────────────────────────────────────────────────────────────────

class TicTacToe:
    """
    A simple Tic-Tac-Toe game engine used as the testbed for all four
    search algorithms.

    Attributes
    ----------
    board : List[int]
        Flat list of length 9 representing the 3×3 grid.
        Values: 1 (X / Maximiser), -1 (O / Minimiser), 0 (empty).
    current_player : int
        1 for Maximiser's turn, -1 for Minimiser's turn.
    """

    WIN_LINES = [
        [0, 1, 2], [3, 4, 5], [6, 7, 8],  # rows
        [0, 3, 6], [1, 4, 7], [2, 5, 8],  # columns
        [0, 4, 8], [2, 4, 6],              # diagonals
    ]

    def __init__(self, board: Optional[List[int]] = None,
                 current_player: int = 1) -> None:
        """
        Initialise the Tic-Tac-Toe game state.

        Parameters
        ----------
        board : List[int], optional
            Starting board configuration. Defaults to an empty board.
        current_player : int
            Which player moves next (1 or -1).
        """
        self.board: List[int] = board if board is not None else [0] * 9
        self.current_player: int = current_player

    # ── Core helpers ─────────────────────────────────────────────────────

    def get_moves(self) -> List[int]:
        """Return indices of empty cells (legal moves)."""
        return [i for i, v in enumerate(self.board) if v == 0]

    def make_move(self, index: int) -> "TicTacToe":
        """
        Return a **new** game state after placing the current player's mark.

        Parameters
        ----------
        index : int
            Board index (0-8) where the move is made.

        Returns
        -------
        TicTacToe
            New game state with the move applied and turn switched.
        """
        new_board = self.board[:]
        new_board[index] = self.current_player
        return TicTacToe(new_board, -self.current_player)

    def check_winner(self) -> Optional[int]:
        """
        Check if a player has won.

        Returns
        -------
        int or None
            1 if X wins, -1 if O wins, None otherwise.
        """
        for line in self.WIN_LINES:
            s = self.board[line[0]] + self.board[line[1]] + self.board[line[2]]
            if s == 3:
                return 1
            if s == -3:
                return -1
        return None

    def is_terminal(self) -> bool:
        """Return True if the game is over (win or draw)."""
        return self.check_winner() is not None or len(self.get_moves()) == 0

    def utility(self) -> int:
        """
        Terminal utility value.

        Returns
        -------
        int
            +1 for X-win, -1 for O-win, 0 for draw.
        """
        winner = self.check_winner()
        return winner if winner is not None else 0

    def display(self) -> str:
        """Pretty-print the board for debugging."""
        symbols = {1: "X", -1: "O", 0: "."}
        rows = []
        for r in range(3):
            rows.append(" ".join(symbols[self.board[r * 3 + c]] for c in range(3)))
        return "\n".join(rows)


# ──────────────────────────────────────────────────────────────────────────────
# ALGORITHM 1 — MINIMAX SEARCH (Vanilla Recursive)
# ──────────────────────────────────────────────────────────────────────────────

class MinimaxSearch:
    """
    Vanilla Minimax search that exhaustively explores the game tree.

    Attributes
    ----------
    nodes_visited : int
        Counter tracking how many states were evaluated during the search.
    """

    def __init__(self) -> None:
        self.nodes_visited: int = 0

    def search(self, state: TicTacToe) -> Tuple[int, Optional[int]]:
        """
        Run Minimax from the given state.

        Parameters
        ----------
        state : TicTacToe
            Current game state.

        Returns
        -------
        Tuple[int, Optional[int]]
            (best_value, best_move) — the optimal game-theoretic value and
            the move index achieving it. ``best_move`` is None at terminal
            states.
        """
        self.nodes_visited = 0
        value, move = self._minimax(state)
        return value, move

    def _minimax(self, state: TicTacToe) -> Tuple[int, Optional[int]]:
        """Recursive Minimax helper."""
        self.nodes_visited += 1

        if state.is_terminal():
            return state.utility(), None

        moves = state.get_moves()
        best_move: Optional[int] = None

        if state.current_player == 1:
            # Maximiser
            best_value = -math.inf
            for move in moves:
                child = state.make_move(move)
                val, _ = self._minimax(child)
                if val > best_value:
                    best_value = val
                    best_move = move
        else:
            # Minimiser
            best_value = math.inf
            for move in moves:
                child = state.make_move(move)
                val, _ = self._minimax(child)
                if val < best_value:
                    best_value = val
                    best_move = move

        return int(best_value), best_move


# ──────────────────────────────────────────────────────────────────────────────
# ALGORITHM 2 — ALPHA-BETA PRUNING SEARCH
# ──────────────────────────────────────────────────────────────────────────────

class AlphaBetaSearch:
    """
    Minimax search augmented with Alpha-Beta pruning.

    Attributes
    ----------
    nodes_visited : int
        Counter tracking how many states were evaluated during the search.
    """

    def __init__(self) -> None:
        self.nodes_visited: int = 0

    def search(self, state: TicTacToe) -> Tuple[int, Optional[int]]:
        """
        Run Alpha-Beta pruning search from the given state.

        Parameters
        ----------
        state : TicTacToe
            Current game state.

        Returns
        -------
        Tuple[int, Optional[int]]
            (best_value, best_move).
        """
        self.nodes_visited = 0
        value, move = self._alpha_beta(state, -math.inf, math.inf)
        return value, move

    def _alpha_beta(self, state: TicTacToe,
                    alpha: float, beta: float) -> Tuple[int, Optional[int]]:
        """
        Recursive Alpha-Beta helper.

        Parameters
        ----------
        state : TicTacToe
            Current game state.
        alpha : float
            Best value the Maximiser can guarantee so far.
        beta : float
            Best value the Minimiser can guarantee so far.

        Returns
        -------
        Tuple[int, Optional[int]]
            (value, move).
        """
        self.nodes_visited += 1

        if state.is_terminal():
            return state.utility(), None

        moves = state.get_moves()
        best_move: Optional[int] = None

        if state.current_player == 1:
            # Maximiser
            best_value = -math.inf
            for move in moves:
                child = state.make_move(move)
                val, _ = self._alpha_beta(child, alpha, beta)
                if val > best_value:
                    best_value = val
                    best_move = move
                alpha = max(alpha, best_value)
                if alpha >= beta:
                    break  # β cut-off
        else:
            # Minimiser
            best_value = math.inf
            for move in moves:
                child = state.make_move(move)
                val, _ = self._alpha_beta(child, alpha, beta)
                if val < best_value:
                    best_value = val
                    best_move = move
                beta = min(beta, best_value)
                if alpha >= beta:
                    break  # α cut-off

        return int(best_value), best_move


# ──────────────────────────────────────────────────────────────────────────────
# ALGORITHM 3 — HEURISTIC ALPHA-BETA (Depth-Limited)
# ──────────────────────────────────────────────────────────────────────────────

def heuristic_eval(state: TicTacToe) -> float:
    """
    Static evaluation / heuristic function for non-terminal Tic-Tac-Toe
    states.

    The heuristic counts the number of open winning lines available to each
    player and returns the difference.  A "line" is *open* for a player if
    none of the three cells is occupied by the opponent.

    Parameters
    ----------
    state : TicTacToe
        The game state to evaluate.

    Returns
    -------
    float
        Positive value favours Maximiser (X), negative favours Minimiser (O).
    """
    winner = state.check_winner()
    if winner is not None:
        return float(winner) * 100.0  # Large magnitude for decisive states

    score = 0.0
    for line in TicTacToe.WIN_LINES:
        vals = [state.board[i] for i in line]
        # Open for X (no O present)
        if -1 not in vals:
            score += 1.0
        # Open for O (no X present)
        if 1 not in vals:
            score -= 1.0
    return score


class HeuristicAlphaBetaSearch:
    """
    Alpha-Beta search with a depth limit and a heuristic evaluation
    function.  When the search reaches the depth limit without hitting a
    terminal state, it calls ``heuristic_eval`` to estimate the utility.

    Attributes
    ----------
    depth_limit : int
        Maximum plies to search.
    nodes_visited : int
        Counter tracking how many states were evaluated during the search.
    """

    def __init__(self, depth_limit: int = 4) -> None:
        """
        Parameters
        ----------
        depth_limit : int
            Maximum search depth (number of plies from root).
        """
        self.depth_limit: int = depth_limit
        self.nodes_visited: int = 0

    def search(self, state: TicTacToe) -> Tuple[float, Optional[int]]:
        """
        Run depth-limited Alpha-Beta search.

        Parameters
        ----------
        state : TicTacToe
            Current game state.

        Returns
        -------
        Tuple[float, Optional[int]]
            (best_value, best_move).
        """
        self.nodes_visited = 0
        value, move = self._hab(state, self.depth_limit, -math.inf, math.inf)
        return value, move

    def _hab(self, state: TicTacToe, depth: int,
             alpha: float, beta: float) -> Tuple[float, Optional[int]]:
        """
        Recursive depth-limited Alpha-Beta helper.

        Parameters
        ----------
        state : TicTacToe
            Current game state.
        depth : int
            Remaining search depth.
        alpha : float
            Current alpha bound.
        beta : float
            Current beta bound.

        Returns
        -------
        Tuple[float, Optional[int]]
            (value, move).
        """
        self.nodes_visited += 1

        if state.is_terminal():
            return float(state.utility()) * 100.0, None

        if depth == 0:
            return heuristic_eval(state), None

        moves = state.get_moves()
        best_move: Optional[int] = None

        if state.current_player == 1:
            best_value = -math.inf
            for move in moves:
                child = state.make_move(move)
                val, _ = self._hab(child, depth - 1, alpha, beta)
                if val > best_value:
                    best_value = val
                    best_move = move
                alpha = max(alpha, best_value)
                if alpha >= beta:
                    break
        else:
            best_value = math.inf
            for move in moves:
                child = state.make_move(move)
                val, _ = self._hab(child, depth - 1, alpha, beta)
                if val < best_value:
                    best_value = val
                    best_move = move
                beta = min(beta, best_value)
                if alpha >= beta:
                    break

        return best_value, best_move


# ──────────────────────────────────────────────────────────────────────────────
# ALGORITHM 4 — MONTE-CARLO TREE SEARCH (MCTS)
# ──────────────────────────────────────────────────────────────────────────────

class MCTSNode:
    """
    A node in the Monte-Carlo search tree.

    Attributes
    ----------
    state : TicTacToe
        Game state at this node.
    parent : MCTSNode or None
        Parent node (None for root).
    move : int or None
        The move (board index) that led from parent to this node.
    children : List[MCTSNode]
        Expanded child nodes.
    untried_moves : List[int]
        Moves not yet expanded.
    visits : int
        Number of times this node has been visited.
    wins : float
        Cumulative reward (from Maximiser's perspective).
    """

    def __init__(self, state: TicTacToe, parent: Optional["MCTSNode"] = None,
                 move: Optional[int] = None) -> None:
        self.state: TicTacToe = state
        self.parent: Optional["MCTSNode"] = parent
        self.move: Optional[int] = move
        self.children: List["MCTSNode"] = []
        self.untried_moves: List[int] = state.get_moves()
        self.visits: int = 0
        self.wins: float = 0.0

    def is_fully_expanded(self) -> bool:
        """Check if all moves have been expanded."""
        return len(self.untried_moves) == 0

    def best_child(self, exploration_weight: float = 1.414) -> "MCTSNode":
        """
        Select the child with the highest UCT (Upper Confidence Bound for
        Trees) value.

        UCT = (wins / visits) + C * sqrt(ln(parent_visits) / visits)

        Parameters
        ----------
        exploration_weight : float
            Exploration constant C (default √2 ≈ 1.414).

        Returns
        -------
        MCTSNode
            Child node with the highest UCT score.
        """
        best_score = -math.inf
        best_node = None
        for child in self.children:
            exploitation = child.wins / child.visits
            exploration = exploration_weight * math.sqrt(
                math.log(self.visits) / child.visits
            )
            uct_score = exploitation + exploration
            if uct_score > best_score:
                best_score = uct_score
                best_node = child
        return best_node


class MonteCarloTreeSearch:
    """
    Monte-Carlo Tree Search implementation with the four canonical phases:
    Selection, Expansion, Simulation (Rollout), and Backpropagation.

    Attributes
    ----------
    iterations : int
        Number of MCTS iterations (playouts) to perform per search call.
    exploration_weight : float
        Exploration constant for UCT.
    """

    def __init__(self, iterations: int = 1000,
                 exploration_weight: float = 1.414) -> None:
        """
        Parameters
        ----------
        iterations : int
            Number of simulation iterations.
        exploration_weight : float
            UCT exploration constant.
        """
        self.iterations: int = iterations
        self.exploration_weight: float = exploration_weight

    def search(self, state: TicTacToe) -> Tuple[Optional[float], Optional[int]]:
        """
        Run MCTS from the given state and return the best move.

        Parameters
        ----------
        state : TicTacToe
            Current game state.

        Returns
        -------
        Tuple[Optional[float], Optional[int]]
            (win_rate_of_best_child, best_move).
            Returns (None, None) if the state is terminal.
        """
        root = MCTSNode(state)

        for _ in range(self.iterations):
            node = self._select(root)
            node = self._expand(node)
            result = self._simulate(node.state)
            self._backpropagate(node, result)

        if not root.children:
            return None, None

        # Choose the child with the most visits (most robust)
        best = max(root.children, key=lambda c: c.visits)
        win_rate = best.wins / best.visits if best.visits > 0 else 0.0
        return win_rate, best.move

    # ── Phase 1: Selection ───────────────────────────────────────────────

    def _select(self, node: MCTSNode) -> MCTSNode:
        """
        Traverse the tree using UCT until reaching a node that is not fully
        expanded or is terminal.

        Parameters
        ----------
        node : MCTSNode
            Starting node (typically root).

        Returns
        -------
        MCTSNode
            The selected node for expansion.
        """
        while not node.state.is_terminal() and node.is_fully_expanded():
            node = node.best_child(self.exploration_weight)
        return node

    # ── Phase 2: Expansion ───────────────────────────────────────────────

    def _expand(self, node: MCTSNode) -> MCTSNode:
        """
        If the selected node has untried moves, expand one at random.

        Parameters
        ----------
        node : MCTSNode
            Node to expand.

        Returns
        -------
        MCTSNode
            Newly created child node (or the same node if terminal).
        """
        if node.state.is_terminal():
            return node

        if node.untried_moves:
            move = random.choice(node.untried_moves)
            node.untried_moves.remove(move)
            child_state = node.state.make_move(move)
            child_node = MCTSNode(child_state, parent=node, move=move)
            node.children.append(child_node)
            return child_node

        return node

    # ── Phase 3: Simulation (Rollout) ────────────────────────────────────

    @staticmethod
    def _simulate(state: TicTacToe) -> float:
        """
        Perform a random rollout from the given state to a terminal state.

        Parameters
        ----------
        state : TicTacToe
            State to simulate from.

        Returns
        -------
        float
            Outcome from Maximiser's perspective:
            +1.0 for X-win, 0.0 for draw, -1.0 for O-win.
        """
        current = TicTacToe(state.board[:], state.current_player)
        while not current.is_terminal():
            move = random.choice(current.get_moves())
            current = current.make_move(move)
        return float(current.utility())

    # ── Phase 4: Backpropagation ─────────────────────────────────────────

    @staticmethod
    def _backpropagate(node: MCTSNode, result: float) -> None:
        """
        Propagate the simulation result back up to the root.

        At each node, the result is stored relative to the **player who
        just moved** to reach that node (i.e., the parent's player).
        We convert the absolute result to the node's perspective.

        Parameters
        ----------
        node : MCTSNode
            Leaf node where the rollout started.
        result : float
            Outcome of the simulation (+1, 0, or -1 for Maximiser).
        """
        while node is not None:
            node.visits += 1
            # The node stores wins from the perspective of the player
            # who *chose* to move here, which is the *opponent* of
            # node.state.current_player (since the turn has flipped).
            player_who_moved = -node.state.current_player
            if player_who_moved == 1:
                node.wins += result          # Maximiser's win
            else:
                node.wins += -result         # Minimiser's win (flip sign)
            node = node.parent


# ──────────────────────────────────────────────────────────────────────────────
# MAIN — Quick Demonstration
# ──────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 60)
    print("  Adversarial Search Algorithms — Tic-Tac-Toe Demo")
    print("=" * 60)

    game = TicTacToe()

    # 1. Minimax
    mm = MinimaxSearch()
    mm_val, mm_move = mm.search(game)
    print(f"\n[Minimax]  Value = {mm_val}, Best Move = {mm_move}, "
          f"Nodes Visited = {mm.nodes_visited}")

    # 2. Alpha-Beta
    ab = AlphaBetaSearch()
    ab_val, ab_move = ab.search(game)
    print(f"[Alpha-Beta]  Value = {ab_val}, Best Move = {ab_move}, "
          f"Nodes Visited = {ab.nodes_visited}")

    # 3. Heuristic Alpha-Beta (depth 4)
    hab = HeuristicAlphaBetaSearch(depth_limit=4)
    hab_val, hab_move = hab.search(game)
    print(f"[Heuristic AB (d=4)]  Value = {hab_val:.2f}, "
          f"Best Move = {hab_move}, Nodes Visited = {hab.nodes_visited}")

    # 4. MCTS (2000 iterations)
    mcts = MonteCarloTreeSearch(iterations=2000)
    mcts_wr, mcts_move = mcts.search(game)
    print(f"[MCTS (2000 iter)]  Win-Rate = {mcts_wr:.3f}, "
          f"Best Move = {mcts_move}")

    print(f"\n✓  Alpha-Beta visited {mm.nodes_visited - ab.nodes_visited} "
          f"fewer nodes than Minimax.")
    print(f"✓  Both returned optimal value = {mm_val} "
          f"(verified: {mm_val == ab_val})")
