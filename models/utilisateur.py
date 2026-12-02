class Utilisateur:
    def __init__(self, login, role, id=None):
        self.id = id
        self.login = login
        self.role = role  # 'admin', 'enseignant' ou 'responsable'

    def est_admin(self):
        return self.role == "admin"

    def __repr__(self):
        return f"Utilisateur({self.login}, {self.role})"