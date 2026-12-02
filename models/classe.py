from utils.validators import valider_non_vide


class Classe:
    def __init__(self, nom, specialite, id=None):
        self.id = id
        self.nom = valider_non_vide(nom, "nom")
        self.specialite = valider_non_vide(specialite, "spécialité")

    def __repr__(self):
        return f"Classe({self.id}, {self.nom})"