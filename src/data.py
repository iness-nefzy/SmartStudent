"""Génération reproductible des données de démonstration."""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "students.csv"

from src.common import FEATURES
TARGET = "echec"


def generate_students(n=1200, seed=42):
    """Une ligne = un étudiant fictif, observations avant la note finale."""
    rng = np.random.default_rng(seed)
    groups = rng.choice(3, n, p=[.34, .38, .28])
    notes = np.clip(rng.normal(np.array([14.0, 11.3, 8.8])[groups], 2.0), 0, 20)
    absences = np.clip(rng.poisson(np.array([2, 5, 10])[groups]), 0, 30)
    revision = np.clip(rng.normal(np.array([3.2, 1.8, .9])[groups], .65), 0, 8)
    sommeil = np.clip(rng.normal(np.array([7.8, 6.7, 5.6])[groups], .85), 3, 12)
    df = pd.DataFrame({
        "note_moyenne": notes.round(1), "absences": absences,
        "heures_revision": revision.round(1), "heures_sommeil": sommeil.round(1),
    })
    # Note future simulée, jamais utilisée comme variable explicative.
    note_finale = (0.8 * df.note_moyenne + 2.8
                   - 0.23 * df.absences + 0.65 * df.heures_revision
                   - 0.40 * (df.heures_sommeil - 7.5).abs()
                   + rng.normal(0, 2.3, n)).clip(0, 20)
    df[TARGET] = (note_finale < 10).astype(int)
    return df


if __name__ == "__main__":
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    data = generate_students()
    data.to_csv(DATA_PATH, index=False)
    print(f"{len(data)} étudiants fictifs enregistrés : {DATA_PATH}")
