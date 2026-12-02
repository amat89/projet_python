from datetime import date
from utils.validators import valider_note, valider_choix

TYPES_EVALUATION = ("devoir", "examen", "tp")


class Note:
    def __init__(self, etudiant_id, matiere_id, type_evaluation, valeur,
                 semestre, date_eval=None, id=None):
        self.id = id
        self.etudiant_id = etudiant_id
        self.matiere_id = matiere_id
        self.type_evaluation = valider_choix(type_evaluation, TYPES_EVALUATION, "type d'évaluation")
        self.valeur = valider_note(valeur)
        self.semestre = valider_choix(semestre, (1, 2), "semestre")
        self.date_eval = date_eval or date.today().isoformat()

    def __repr__(self):
        return f"Note({self.type_evaluation}, {self.valeur})"