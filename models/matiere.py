from utils.validators import valider_non_vide, valider_coefficient


class Matiere:
    def __init__(self, nom, coefficient, id=None):
        self.id = id
        self.nom = valider_non_vide(nom, "nom")
        self.coefficient = valider_coefficient(coefficient)

    def __repr__(self):
        return f"Matiere({self.id}, {self.nom}, coef={self.coefficient})"