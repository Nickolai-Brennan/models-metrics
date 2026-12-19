"""Provisional GolfDB+ Star Status scoring from comparable metric percentiles."""
import math

WEIGHTS = {"recognition": .30, "social": .30, "live": .25, "endorsements": .15}
METRICS = {
    "recognition": {"survey": .60, "unique_followers": .40},
    "social": {"followers": .40, "engagement": .35, "mentions": .25},
    "live": {"gallery": .50, "share": .30, "broadcast": .20},
    "endorsements": {"active": .50, "categories": .30, "campaigns": .20},
}

def checked(value):
    """Reject nonnumeric and nonfinite values, including booleans."""
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("Expected finite number")
    return value

def percentile(value, cohort):
    """Midrank against a frozen comparable cohort including the target."""
    checked(value)
    values = [checked(x) for x in cohort]
    if len(values) < 30 or value not in values:
        raise ValueError("Need at least 30 comparable observations including target")
    return 100 * (sum(x < value for x in values) + .5 * sum(x == value for x in values)) / len(values)

def tier(value):
    checked(value)
    if not 0 <= value <= 100:
        raise ValueError("Score outside range")
    for floor, name in [(90, "Global star"), (75, "Major star"), (60, "Recognized player"), (40, "Emerging visibility"), (0, "Limited measured visibility")]:
        if value >= floor:
            return name

def calculate(inputs):
    """Score supplied metric percentiles; missing values remain unknown."""
    if set(inputs) - set(WEIGHTS):
        raise ValueError("Unknown component")
    components = {}
    for component, weights in METRICS.items():
        metrics = inputs.get(component, {})
        if set(metrics) - set(weights):
            raise ValueError("Unknown metric")
        present = {}
        for metric, value in metrics.items():
            if value is not None:
                checked(value)
                if not 0 <= value <= 100:
                    raise ValueError("Percentile outside range")
                present[metric] = value
        coverage = sum(weights[m] for m in present)
        components[component] = {
            "coverage": coverage,
            "score": sum(weights[m] * v for m, v in present.items()) / coverage if coverage >= .60 - 1e-12 else None,
        }
    coverage = sum(WEIGHTS[k] for k, v in components.items() if v["score"] is not None)
    result = None
    if coverage >= .70 - 1e-12:
        result = sum(WEIGHTS[k] * v["score"] for k, v in components.items() if v["score"] is not None) / coverage
        result = min(100, max(0, result))
    full = all(v["score"] is not None for v in components.values())
    return {"score": result, "tier": tier(result) if result is not None else None,
            "coverage": coverage, "status": "complete_provisional" if full else "partial_provisional",
            "components": components}

if __name__ == "__main__":
    import json
    import sys
    with open(sys.argv[1], encoding="utf-8") as handle:
        print(json.dumps(calculate(json.load(handle)), indent=2))
