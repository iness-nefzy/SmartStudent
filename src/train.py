"""Entraînement et évaluation de deux modèles réutilisables."""
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, roc_auc_score, confusion_matrix,
                             silhouette_score)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src.data import ROOT, DATA_PATH, FEATURES, TARGET

MODEL_PATH = ROOT / "models" / "smartstudent.joblib"
METRICS_PATH = ROOT / "models" / "metrics.json"
PORTABLE_PATH = ROOT / "models" / "portable.json"


def load_data(path=DATA_PATH):
    df = pd.read_csv(path)
    if df[FEATURES + [TARGET]].isna().any().any():
        raise ValueError("Valeurs manquantes dans les données.")
    if df.duplicated().any():
        # Les observations identiques ne peuvent pas se retrouver dans les deux sous-ensembles.
        df = df.drop_duplicates().reset_index(drop=True)
    return df


def split_data(df):
    return train_test_split(df[FEATURES], df[TARGET], test_size=.2,
                            stratify=df[TARGET], random_state=42)


def train_classifier(X_train, y_train):
    model = Pipeline([("scaler", StandardScaler()),
                      ("classifier", LogisticRegression(max_iter=1000, random_state=42))])
    model.fit(X_train, y_train)
    return model


def evaluate_classifier(model, X_test, y_test):
    pred = model.predict(X_test)
    prob = model.predict_proba(X_test)[:, 1]
    return {"accuracy": float(accuracy_score(y_test, pred)),
            "precision": float(precision_score(y_test, pred, zero_division=0)),
            "recall": float(recall_score(y_test, pred, zero_division=0)),
            "f1": float(f1_score(y_test, pred, zero_division=0)),
            "roc_auc": float(roc_auc_score(y_test, prob)),
            "confusion_matrix": confusion_matrix(y_test, pred, labels=[0, 1]).tolist(),
            "test_size": len(y_test)}


def train_clusters(X_train):
    scaler = StandardScaler().fit(X_train)
    scaled = scaler.transform(X_train)
    scores, candidates = {}, {}
    for k in range(2, 7):
        km = KMeans(n_clusters=k, random_state=42, n_init=10).fit(scaled)
        scores[k] = float(silhouette_score(scaled, km.labels_))
        candidates[k] = km
    best_k = max(scores, key=scores.get)
    model = Pipeline([("scaler", scaler), ("kmeans", candidates[best_k])])
    return model, scores


def cluster_profiles(model, X_train):
    labels = model.predict(X_train)
    frame = X_train.assign(cluster=labels)
    means = frame.groupby("cluster")[FEATURES].mean()
    counts = frame.groupby("cluster").size()
    # Noms descriptifs, basés sur les centres, pas sur la cible echec.
    profiles = {}
    for label, row in means.iterrows():
        if row.note_moyenne >= 12 and row.absences <= 5:
            name = "Habitudes régulières"
        elif row.absences >= 7 or row.note_moyenne < 10:
            name = "Habitudes à renforcer"
        else:
            name = "Habitudes intermédiaires"
        profiles[int(label)] = {"name": name, "count": int(counts[label]),
                                "means": {f: round(float(row[f]), 2) for f in FEATURES}}
    return profiles


def train_and_save():
    df = load_data()
    X_train, X_test, y_train, y_test = split_data(df)
    classifier = train_classifier(X_train, y_train)
    clustering, scores = train_clusters(X_train)
    profiles = cluster_profiles(clustering, X_train)
    metrics = {"classification": evaluate_classifier(classifier, X_test, y_test),
               "clustering": {"k": clustering.named_steps["kmeans"].n_clusters,
                              "silhouette_train": scores,
                              "silhouette_test": float(silhouette_score(
                                  clustering.named_steps["scaler"].transform(X_test),
                                  clustering.predict(X_test))),
                              "profiles": profiles},
               "data": {"rows": len(df), "train_size": len(X_train),
                        "failure_rate": float(df[TARGET].mean())}}
    artifact = {"classifier": classifier, "clustering": clustering, "profiles": profiles}
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(artifact, MODEL_PATH)
    # Export des paramètres appris, pour une inférence Python sans DLL.
    cs = classifier.named_steps["scaler"]
    ls = classifier.named_steps["classifier"]
    ks = clustering.named_steps["scaler"]
    km = clustering.named_steps["kmeans"]
    portable = {
        "features": FEATURES,
        "classification": {"mean": cs.mean_.tolist(), "scale": cs.scale_.tolist(),
                           "coef": ls.coef_[0].tolist(), "intercept": float(ls.intercept_[0])},
        "clustering": {"mean": ks.mean_.tolist(), "scale": ks.scale_.tolist(),
                       "centers": km.cluster_centers_.tolist()},
        "profiles": profiles,
    }
    PORTABLE_PATH.write_text(json.dumps(portable, ensure_ascii=False, indent=2), encoding="utf-8")
    METRICS_PATH.write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    return artifact, metrics


if __name__ == "__main__":
    _, metrics = train_and_save()
    print(json.dumps(metrics, ensure_ascii=False, indent=2))
