"""Prédiction via scikit-learn."""
import pandas as pd
from src.common import FEATURES, validate, recommendations

def predict(payload, artifact):
    values = validate(payload)
    frame = pd.DataFrame([values], columns=FEATURES)
    probability = float(artifact["classifier"].predict_proba(frame)[0, 1])
    cluster = int(artifact["clustering"].predict(frame)[0])
    level = "Élevé" if probability >= .7 else "Modéré" if probability >= .3 else "Faible"
    return {"probability": round(probability, 4), "level": level, "cluster": cluster,
            "profile": artifact["profiles"][cluster], "recommendations": recommendations(values)}
