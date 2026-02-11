"""Sensitivity Analysis: vary criteria weights and show how rankings change."""
import numpy as np
from typing import Optional

from app.services.mcdm import MCDMEngine
from app.models.schemas import MCDMRequest, MCDMResult


def run_sensitivity(
    alternatives: list[str],
    criteria_matrix: list[list[float]],
    base_weights: list[float],
    variations: Optional[list[dict]] = None,
) -> dict:
    """
    Run MCDM with base weights and with each variation.
    variations: list of {"name": str, "weights": list[float]}
    Returns: {
        "base": MCDMResult,
        "variations": [{"name": str, "result": MCDMResult, "rank_changes": ...}]
    }
    """
    base_request = MCDMRequest(
        alternatives=alternatives,
        criteria_matrix=criteria_matrix,
        weights=base_weights,
        method="wsm",
    )
    base_result = MCDMEngine.compute(base_request)
    base_rank = {r["alternative"]: r["rank"] for r in base_result.rankings}

    out = {
        "base": base_result.model_dump(),
        "variations": [],
    }
    if not variations:
        return out

    for v in variations:
        name = v.get("name", "unnamed")
        w = v.get("weights", base_weights)
        req = MCDMRequest(
            alternatives=alternatives,
            criteria_matrix=criteria_matrix,
            weights=w,
            method="wsm",
        )
        res = MCDMEngine.compute(req)
        new_rank = {r["alternative"]: r["rank"] for r in res.rankings}
        rank_changes = {
            alt: new_rank.get(alt, 0) - base_rank.get(alt, 0)
            for alt in alternatives
        }
        out["variations"].append({
            "name": name,
            "result": res.model_dump(),
            "rank_changes": rank_changes,
        })
    return out
