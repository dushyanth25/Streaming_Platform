"""Optimization Engine: Linear Programming for strategy mix (PuLP)."""
from typing import Optional

import numpy as np

try:
    import pulp
    PULP_AVAILABLE = True
except ImportError:
    PULP_AVAILABLE = False

from app.models.schemas import OptimizationRequest, OptimizationResult


class OptimizationEngine:
    """
    Linear program:
    - Decision variables: weight per strategy in [0, 1]
    - Constraint: sum(weights) = 1
    - Objective: maximize weighted sum of objective coefficients (e.g. expected utility)
    Optional: extra linear constraints on weights.
    """

    @staticmethod
    def compute(request: OptimizationRequest) -> OptimizationResult:
        if not PULP_AVAILABLE:
            return OptimizationEngine._fallback(request)
        return OptimizationEngine._solve_pulp(request)

    @staticmethod
    def _solve_pulp(request: OptimizationRequest) -> OptimizationResult:
        n = len(request.strategy_ids)
        coeffs = request.objective_coefficients
        if len(coeffs) != n:
            coeffs = list(coeffs) + [0.0] * (n - len(coeffs))
        coeffs = coeffs[:n]

        prob = pulp.LpProblem("StrategyMix", pulp.LpMaximize)
        weights = [pulp.LpVariable(f"w_{i}", lowBound=0, upBound=1) for i in range(n)]
        prob += pulp.lpSum(coeffs[i] * weights[i] for i in range(n)), "Objective"
        prob += pulp.lpSum(weights) == 1, "WeightsSum"

        if request.constraints:
            for c in request.constraints:
                # e.g. {"type": "linear", "coefficients": [...], "sense": "<=", "rhs": 1}
                coeff = c.get("coefficients", [])
                sense = c.get("sense", "<=")
                rhs = c.get("rhs", 0)
                if len(coeff) != n:
                    coeff = coeff + [0.0] * (n - len(coeff))
                expr = pulp.lpSum(coeff[i] * weights[i] for i in range(n))
                if sense == "<=":
                    prob += expr <= rhs
                elif sense == ">=":
                    prob += expr >= rhs
                else:
                    prob += expr == rhs

        prob.solve(pulp.PULP_CBC_CMD(msg=0))
        status = pulp.LpStatus[prob.status]
        if prob.status != pulp.LpStatusOptimal:
            return OptimizationResult(
                optimal_weights=[1.0 / n] * n,
                strategy_ids=request.strategy_ids,
                objective_value=0.0,
                status=status,
                message=f"Solver status: {status}",
            )
        optimal = [pulp.value(weights[i]) for i in range(n)]
        obj_val = pulp.value(prob.objective)
        return OptimizationResult(
            optimal_weights=optimal,
            strategy_ids=request.strategy_ids,
            objective_value=float(obj_val),
            status="Optimal",
            message=None,
        )

    @staticmethod
    def _fallback(request: OptimizationRequest) -> OptimizationResult:
        """If PuLP not available: normalize coefficients to get a distribution."""
        n = len(request.strategy_ids)
        coeffs = np.array(request.objective_coefficients[:n] if request.objective_coefficients else [1.0] * n)
        if len(coeffs) < n:
            coeffs = np.array(list(coeffs) + [0.0] * (n - len(coeffs)))
        coeffs = np.clip(coeffs, 0, None)
        s = coeffs.sum()
        if s <= 0:
            weights = np.ones(n) / n
        else:
            weights = coeffs / s
        obj = float(np.dot(weights, coeffs))
        return OptimizationResult(
            optimal_weights=weights.tolist(),
            strategy_ids=request.strategy_ids,
            objective_value=obj,
            status="Fallback (no PuLP)",
            message="PuLP not installed; used normalized coefficients.",
        )
