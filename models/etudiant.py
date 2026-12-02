from utils.validators import valider_non_vide, valider_email


class Etudiant:
    def __init__(self, nom, prenom, classe_id, email=None, id=None):
        self.id = id
        self.nom = valider_non_vide(nom, "nom")
        self.prenom = valider_non_vide(prenom, "prénom")
        self.classe_id = classe_id
        self.email = valider_email(email)

    def nom_complet(self):
        return f"{self.prenom} {self.nom}"

    def __repr__(self):
        return f"Etudiant({self.id}, {self.nom_complet()})"