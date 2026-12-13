"""Validation commune, sans dépendance externe."""
import math

FEATURES = ["note_moyenne", "absences", "heures_revision", "heures_sommeil"]

BOUNDS = {"note_moyenne": (0, 20), "absences": (0, 30),
          "heures_revision": (0, 8), "heures_sommeil": (3, 12)}


def validate(payload):
    if not isinstance(payload, dict):
        raise ValueError("Les données doivent être un objet JSON.")
    result = {}
    for feature in FEATURES:
        try:
            value = float(payload[feature])
        except (KeyError, TypeError, ValueError):
            raise ValueError(f"Valeur invalide pour {feature}.") from None
        lo, hi = BOUNDS[feature]
        if not math.isfinite(value) or not lo <= value <= hi:
            raise ValueError(f"{feature} doit être compris entre {lo} et {hi}.")
        if feature == "absences" and not value.is_integer():
            raise ValueError("Le nombre d'absences doit être entier.")
        result[feature] = value
    return result


def recommendations(v):
    tips = []
    if v["note_moyenne"] < 10:
        tips.append("Reprendre les exercices difficiles et demander un accompagnement à un enseignant.")
    if v["absences"] >= 5:
        tips.append("Identifier les cours manqués et organiser un rattrapage avec les supports de cours.")
    if v["heures_revision"] < 2:
        tips.append("Planifier des séances de révision régulières avec des objectifs réalisables.")
    if v["heures_sommeil"] < 7:
        tips.append("Prévoir une routine de coucher régulière et éviter les révisions tardives.")
    if not tips:
        tips.append("Maintenir les habitudes actuelles et vérifier régulièrement les progrès.")
    return tips

