"""MCDM Engine: Weighted Sum Model (WSM) and Weighted Product Model (WPM)."""
import numpy as np
from app.models.schemas import MCDMRequest, MCDMResult


class MCDMEngine:
    """
    Multi-Criteria Decision Making.
    Criteria order: revenue, user_satisfaction, legal_risk, brand_reputation.
    Scores in criteria_matrix are assumed in [0, 1]; higher is better for all
    (legal_risk can be stored as 1 - risk so higher = safer).
    """

    @staticmethod
    def compute(request: MCDMRequest) -> MCDMResult:
        alternatives = request.alternatives
        matrix = np.array(request.criteria_matrix, dtype=float)
        weights = np.array(request.weights, dtype=float)
        method = (request.method or "wsm").lower().strip()

        n, m = matrix.shape
        if n != len(alternatives) or len(weights) != m:
            # Pad or truncate
            weights = weights[:m] if len(weights) >= m else list(weights) + [0.0] * (m - len(weights))
            weights = np.array(weights[:m])
        w_sum = weights.sum()
        if w_sum <= 0:
            weights = np.ones(m) / m
        else:
            weights = weights / w_sum

        if method == "wpm":
            scores = MCDMEngine._wpm(matrix, weights)
        else:
            scores = MCDMEngine._wsm(matrix, weights)

        # Rank by score descending
        order = np.argsort(-scores)
        rankings = []
        for rank, idx in enumerate(order, start=1):
            rankings.append({
                "alternative": alternatives[idx],
                "score": float(scores[idx]),
                "rank": rank,
            })
        return MCDMResult(
            rankings=rankings,
            method=method.upper(),
            weights_used=weights.tolist(),
        )

    @staticmethod
    def _wsm(matrix: np.ndarray, weights: np.ndarray) -> np.ndarray:
        """Weighted Sum Model: score_i = sum_j w_j * x_ij."""
        return matrix @ weights

    @staticmethod
    def _wpm(matrix: np.ndarray, weights: np.ndarray) -> np.ndarray:
        """Weighted Product Model: score_i = prod_j (x_ij)^w_j. Avoid zeros."""
        eps = 1e-10
        matrix_safe = np.clip(matrix, eps, 1.0)
        log_scores = np.log(matrix_safe) @ weights
        return np.exp(log_scores)
