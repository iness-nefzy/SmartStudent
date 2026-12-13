"""Inférence exacte des modèles exportés, en Python standard uniquement."""
import json
import math
from pathlib import Path
from src.common import FEATURES, validate, recommendations

ROOT = Path(__file__).resolve().parents[1]


def load_artifacts():
    with (ROOT / "models" / "portable.json").open(encoding="utf-8") as file:
        artifact = json.load(file)
    with (ROOT / "models" / "metrics.json").open(encoding="utf-8") as file:
        metrics = json.load(file)
    if artifact["features"] != FEATURES:
        raise ValueError("Ordre des variables incompatible.")
    return artifact, metrics


def standardize(values, params):
    return [(v - mean) / scale for v, mean, scale in zip(values, params["mean"], params["scale"])]


def predict(payload, artifact):
    validated = validate(payload)
    values = [validated[f] for f in FEATURES]
    logit = artifact["classification"]
    scaled = standardize(values, logit)
    z = logit["intercept"] + sum(v * c for v, c in zip(scaled, logit["coef"]))
    probability = 1 / (1 + math.exp(-z)) if z >= 0 else math.exp(z) / (1 + math.exp(z))
    clustering = artifact["clustering"]
    coords = standardize(values, clustering)
    cluster = min(range(len(clustering["centers"])),
                  key=lambda i: sum((v - c)**2 for v, c in zip(coords, clustering["centers"][i])))
    level = "Élevé" if probability >= .7 else "Modéré" if probability >= .3 else "Faible"
    return {"probability": round(probability, 4), "level": level, "cluster": cluster,
            "profile": artifact["profiles"][str(cluster)], "recommendations": recommendations(validated)}
