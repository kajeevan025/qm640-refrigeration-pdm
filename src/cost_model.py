"""RQ4: confusion-matrix -> cost mapping and sensitivity analysis.

- Map confusion-matrix cells to costs (TP -> savings, FN -> spoilage + downtime, FP -> inspection cost)
- Parameterize with FAO food-loss valuations
- Scenario + sensitivity analysis over uncertain cost parameters
- Output: Net Cost Saving = Reactive cost - Predictive cost
"""

from dataclasses import dataclass


@dataclass
class CostParameters:
    tp_savings: float
    fn_cost: float
    fp_cost: float
    tn_cost: float = 0.0


def net_cost_saving(tp: int, fp: int, fn: int, tn: int, params: CostParameters) -> float:
    """Compute total predictive-maintenance cost/benefit from confusion-matrix counts."""
    return (
        tp * params.tp_savings
        - fn * params.fn_cost
        - fp * params.fp_cost
        - tn * params.tn_cost
    )


def sensitivity_analysis(tp: int, fp: int, fn: int, tn: int, base_params: CostParameters, param_name: str, values: list[float]) -> list[dict]:
    """Vary one cost parameter across `values` and recompute net cost saving for each."""
    results = []
    for value in values:
        params = CostParameters(**{**base_params.__dict__, param_name: value})
        saving = net_cost_saving(tp, fp, fn, tn, params)
        results.append({param_name: value, "net_cost_saving": saving})
    return results
