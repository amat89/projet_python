from models.classe import Classe


class ClasseService:
    def __init__(self, database):
        self.db = database

    def ajouter(self, classe):
        with self.db.get_connection() as conn:
            cur = conn.execute(
                "INSERT INTO classe (nom, specialite) VALUES (?, ?)",
                (classe.nom, classe.specialite),
            )
            classe.id = cur.lastrowid
        return classe

    def modifier(self, classe):
        with self.db.get_connection() as conn:
            conn.execute(
                "UPDATE classe SET nom=?, specialite=? WHERE id=?",
                (classe.nom, classe.specialite, classe.id),
            )

    def supprimer(self, classe_id):
        with self.db.get_connection() as conn:
            conn.execute("DELETE FROM classe WHERE id=?", (classe_id,))

    def lister(self):
        with self.db.get_connection() as conn:
            rows = conn.execute("SELECT * FROM classe ORDER BY nom").fetchall()
        return [Classe(r["nom"], r["specialite"], r["id"]) for r in rows]