"""Game Theory Engine: Maximin, Minimax, Nash equilibrium (basic)."""
import numpy as np
from typing import Optional

from app.models.schemas import GameTheoryRequest, GameTheoryResult


class GameTheoryEngine:
    """
    Zero-sum / general two-player matrix game analysis.
    - Maximin: we choose strategy that maximizes our minimum payoff (conservative).
    - Minimax: opponent minimizes our maximum (if zero-sum).
    - Nash: pure-strategy Nash equilibria (conceptual).
    """

    @staticmethod
    def compute(request: GameTheoryRequest) -> GameTheoryResult:
        matrix = np.array(request.payoff_matrix)
        if matrix.size == 0:
            return GameTheoryResult(
                maximin_value=0.0,
                maximin_strategy_index=0,
                interpretation="Empty payoff matrix.",
            )
        maximize = request.maximize
        if not maximize:
            matrix = -matrix  # minimize our payoff <=> maximize -payoff

        n_rows, n_cols = matrix.shape

        # ----- Maximin (row player = us) -----
        row_mins = np.min(matrix, axis=1)
        maximin_val = float(np.max(row_mins))
        maximin_idx = int(np.argmax(row_mins))

        # ----- Minimax (column player minimizes our max) -----
        col_maxs = np.max(matrix, axis=0)
        minimax_val = float(np.min(col_maxs))
        minimax_col_idx = int(np.argmin(col_maxs))
        # Which row gives us that value in that column?
        col_vals = matrix[:, minimax_col_idx]
        minimax_row_idx = int(np.argmax(col_vals))

        # ----- Saddle point (if maximin == minimax) -----
        saddle = None
        if abs(maximin_val - minimax_val) < 1e-9:
            saddle = (maximin_idx, minimax_col_idx)

        # ----- Pure-strategy Nash (conceptual) -----
        # Row best response to each column; column best response to each row.
        nash_pairs = []
        for r in range(n_rows):
            for c in range(n_cols):
                # Row r is best response to column c?
                if np.argmax(matrix[:, c]) == r:
                    # Column c is best response to row r? (assuming column minimizes our payoff)
                    if np.argmin(matrix[r, :]) == c:
                        nash_pairs.append((r, c))
        if not nash_pairs and saddle:
            nash_pairs = [saddle]

        interpretation = _build_interpretation(
            maximize=request.maximize,
            maximin_val=maximin_val,
            maximin_idx=maximin_idx,
            minimax_val=minimax_val,
            saddle=saddle,
            nash_pairs=nash_pairs,
        )

        return GameTheoryResult(
            maximin_value=maximin_val if maximize else -maximin_val,
            maximin_strategy_index=maximin_idx,
            minimax_value=minimax_val if maximize else -minimax_val,
            minimax_strategy_index=minimax_row_idx,
            nash_equilibrium=nash_pairs if nash_pairs else None,
            saddle_point=saddle,
            interpretation=interpretation,
        )


def _build_interpretation(
    maximize: bool,
    maximin_val: float,
    maximin_idx: int,
    minimax_val: float,
    saddle: Optional[tuple],
    nash_pairs: list,
) -> str:
    direction = "maximize" if maximize else "minimize"
    parts = [
        f"Conservative (maximin) strategy: choose row {maximin_idx + 1} "
        f"guaranteeing at least {maximin_val:.3f}.",
        f"Opponent's best response (minimax) limits payoff to {minimax_val:.3f}.",
    ]
    if saddle:
        parts.append(f"Saddle point at ({saddle[0] + 1}, {saddle[1] + 1}); equilibrium is stable.")
    if nash_pairs:
        parts.append(f"Pure-strategy Nash equilibrium/a at: {nash_pairs}.")
    return " ".join(parts)
