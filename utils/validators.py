import re


class ValidationError(Exception):
    """Erreur de validation des données saisies."""


def valider_note(valeur):
    try:
        valeur = float(valeur)
    except (TypeError, ValueError):
        raise ValidationError("La note doit être un nombre.")
    if not 0 <= valeur <= 20:
        raise ValidationError("La note doit être comprise entre 0 et 20.")
    return valeur


def valider_email(email):
    if email and not re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", email):
        raise ValidationError("Adresse e-mail invalide.")
    return email


def valider_non_vide(valeur, champ):
    if not valeur or not str(valeur).strip():
        raise ValidationError(f"Le champ « {champ} » est obligatoire.")
    return str(valeur).strip()


def valider_coefficient(valeur):
    try:
        valeur = float(valeur)
    except (TypeError, ValueError):
        raise ValidationError("Le coefficient doit être un nombre.")
    if valeur <= 0:
        raise ValidationError("Le coefficient doit être strictement positif.")
    return valeur


def valider_choix(valeur, choix, champ):
    if valeur not in choix:
        raise ValidationError(f"« {champ} » doit être parmi : {', '.join(map(str, choix))}.")
    return valeur