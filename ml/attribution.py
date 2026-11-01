"""Small, model-faithful helpers for local explanations of linear classifiers."""
from __future__ import annotations

from typing import Any, Callable, Iterable

import numpy as np
from scipy import sparse


def linear_attributions(
    classifier: Any,
    transformed_row: Any,
    feature_names: Iterable[str],
    target_label: Any,
) -> list[tuple[str, float]]:
    """Return signed feature contributions to a binary classifier's target logit."""
    classes = list(getattr(classifier, "classes_", []))
    coefficients = getattr(classifier, "coef_", None)
    if len(classes) != 2 or coefficients is None or coefficients.shape[0] != 1:
        return []
    try:
        target_index = classes.index(target_label)
    except ValueError:
        return []

    if sparse.issparse(transformed_row):
        values = transformed_row.getrow(0).toarray().ravel()
    else:
        values = np.asarray(transformed_row).reshape(1, -1)[0]

    # sklearn's binary coef_ points toward classes_[1]. Flip it when explaining
    # classes_[0], so positive values always mean "toward the requested class".
    sign = 1.0 if target_index == 1 else -1.0
    weights = np.asarray(coefficients[0]).ravel() * sign
    if len(values) != len(weights):
        return []

    names = list(feature_names)
    if len(names) != len(values):
        return []
    return [(str(name), float(value * weight)) for name, value, weight in zip(names, values, weights)]


def attribution_signals(
    attributions: Iterable[tuple[str, float]],
    *,
    source: str,
    describe_feature: Callable[[str], str] | None = None,
    limit: int = 5,
) -> list[dict[str, Any]]:
    """Build concise signals from the strongest signed model contributions."""
    rows = [(name, value) for name, value in attributions if abs(value) > 1e-8]
    selected = sorted(rows, key=lambda row: abs(row[1]), reverse=True)[:limit]

    describe = describe_feature or (lambda feature: feature)
    signals = []
    for index, (feature, contribution) in enumerate(selected):
        direction = "raises_risk" if contribution > 0 else "lowers_risk"
        effect = "increased" if contribution > 0 else "lowered"
        readable = describe(feature)
        impact = "high" if index == 0 else ("medium" if index < 3 else "low")
        signals.append({
            "code": f"{source}:{feature}",
            "source": source,
            "direction": direction,
            "contribution": round(contribution, 6),
            "name": readable,
            "explanation": f"This feature {effect} the phishing score in the trained {source.replace('_', ' ')} model.",
            "impact": impact,
        })
    return signals
