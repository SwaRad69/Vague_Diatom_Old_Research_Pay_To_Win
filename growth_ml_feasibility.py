"""Evaluate growth prediction on held-out BCO-DMO 746398 condition blocks."""

import csv
import json
import math
import platform
from collections import Counter
from dataclasses import dataclass
from itertools import combinations

import numpy as np
import sklearn
from sklearn.base import clone
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

from baseline import BCO_DATA, LIGHT_RECIPES, NOTEBOOK, check_bco_file, published_light_inputs

RIDGE_ALPHA = 1.0
FEATURES = ("temperature_deg_c", "irradiance_umol_photons_m2_s", "high_co2", "nitrate_limited")


@dataclass(frozen=True)
class Observation:
    temperature: float
    irradiance: float
    treatment: str
    nitrogen: str
    gas_co2: str
    date: str
    growth: float

    @property
    def features(self):
        return self.temperature, self.irradiance, self.treatment[1] == "H", self.nitrogen == "NO3"

    @property
    def regime(self):
        return f"{self.nitrogen}/{self.treatment}"


def read_observations():
    checksum = check_bco_file(BCO_DATA)
    if checksum["status"] != "verified":
        raise ValueError(f"Expected the version 1 cyclostat file: {checksum}")

    with BCO_DATA.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    observations = []
    for row in rows:
        if row["growth"] in {"", "nd"}:
            continue
        treatment, nitrogen = row["treatment"], row["Limiting_factor"]
        if treatment not in {"LL", "LH", "HL", "HH"} or nitrogen not in {"NO3", "temp"}:
            raise ValueError(f"Unrecognized treatment at {row['date']}")
        temperature, irradiance, growth = (float(row[key]) for key in ("temp", "irradiance", "growth"))
        if not all(map(math.isfinite, (temperature, irradiance, growth))):
            raise ValueError(f"Nonfinite condition or growth at {row['date']}")
        observations.append(Observation(
            temperature, irradiance, treatment, nitrogen, row["pCO2"], row["date"], growth
        ))

    cells = Counter((item.temperature, item.regime) for item in observations)
    audit = {
        "dataset_md5": checksum["actual_md5"],
        "deposited_rows": len(rows),
        "usable_rows": len(observations),
        "rows_missing_growth": len(rows) - len(observations),
        "condition_cells": len(cells),
        "cells_with_multiple_observations": sum(count > 1 for count in cells.values()),
        "unique_measurement_dates": len({item.date for item in observations}),
        "growth_range_per_day": [min(item.growth for item in observations), max(item.growth for item in observations)],
        "irradiance_levels": sorted({item.irradiance for item in observations}),
        "usable_rows_with_co2_range": sum("-" in item.gas_co2 for item in observations),
        "nitrogen_counts": dict(sorted(Counter(item.nitrogen for item in observations).items())),
        "observed_regimes": dict(sorted(Counter(item.regime for item in observations).items())),
        "missing_growth_by_regime": dict(sorted(Counter(
            f"{row['Limiting_factor']}/{row['treatment']}" for row in rows if row["growth"] in {"", "nd"}
        ).items())),
        "features": FEATURES,
    }
    return observations, audit


def response_surface(features):
    interactions = [
        features[:, first] * features[:, second]
        for first, second in combinations(range(features.shape[1]), 2)
    ]
    return np.column_stack((features, features[:, 0] ** 2, *interactions))


def models():
    return {
        "training_mean": DummyRegressor(strategy="mean"),
        "additive_ols": LinearRegression(),
        "additive_ridge": make_pipeline(StandardScaler(), Ridge(alpha=RIDGE_ALPHA)),
        "response_surface_ridge": make_pipeline(
            StandardScaler(), FunctionTransformer(response_surface), StandardScaler(),
            Ridge(alpha=RIDGE_ALPHA),
        ),
    }


def errors(measured, predicted):
    residual = measured - predicted
    return {"mae": float(np.mean(np.abs(residual))), "rmse": float(np.sqrt(np.mean(residual ** 2)))}


def evaluate(features, measured, groups):
    estimators = models()
    predictions = {name: np.full(measured.shape, np.nan) for name in estimators}
    blocks = {}

    for train, test in LeaveOneGroupOut().split(features, groups=groups):
        group = str(groups[test[0]])
        block = {"test_rows": len(test), "train_rows": len(train), "errors": {}}
        for name, estimator in estimators.items():
            fitted = clone(estimator).fit(features[train], measured[train])
            predicted = fitted.predict(features[test])
            predictions[name][test] = predicted
            block["errors"][name] = errors(measured[test], predicted)
        blocks[group] = block

    pooled = {name: errors(measured, predicted) for name, predicted in predictions.items()}
    block_average = {
        name: {
            metric: float(np.mean([block["errors"][name][metric] for block in blocks.values()]))
            for metric in ("mae", "rmse")
        }
        for name in estimators
    }
    return {
        "pooled_errors_per_day": pooled,
        "equal_block_mean_errors_per_day": block_average,
        "blocks": blocks,
        "negative_predictions": {name: int((predicted < 0).sum()) for name, predicted in predictions.items()},
    }


def mechanistic_audit(observations):
    # Inspect the existing paper replay's calibration, without using any cyclostat outcomes.
    references = {}
    for irradiance in LIGHT_RECIPES:
        inputs, _, _ = published_light_inputs(NOTEBOOK, irradiance)
        references[irradiance] = inputs["mu_d"]
    cyclostat_irradiances = {item.irradiance for item in observations}
    return {
        "published_growth_used_in_replay_nutrient_bounds_per_day": references,
        "cyclostat_irradiances_without_matching_acclimation": sorted(cyclostat_irradiances - references.keys()),
        "independent_cyclostat_fba_predictions_available": False,
        "hybrid_evaluated": False,
    }


def main():
    observations, audit = read_observations()
    features = np.array([item.features for item in observations], dtype=float)
    measured = np.array([item.growth for item in observations])
    result = {
        "software": {"python": platform.python_version(), "numpy": np.__version__, "sklearn": sklearn.__version__},
        "audit": audit,
        "fixed_ridge_alpha": RIDGE_ALPHA,
        "temperature_holdout": evaluate(features, measured, np.array([item.temperature for item in observations])),
        "regime_holdout": evaluate(features, measured, np.array([item.regime for item in observations])),
        "mechanistic_audit": mechanistic_audit(observations),
    }
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
