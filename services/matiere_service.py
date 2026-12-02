from models.matiere import Matiere


class MatiereService:
    def __init__(self, database):
        self.db = database

    def ajouter(self, matiere):
        with self.db.get_connection() as conn:
            cur = conn.execute(
                "INSERT INTO matiere (nom, coefficient) VALUES (?, ?)",
                (matiere.nom, matiere.coefficient),
            )
            matiere.id = cur.lastrowid
        return matiere

    def modifier(self, matiere):
        with self.db.get_connection() as conn:
            conn.execute(
                "UPDATE matiere SET nom=?, coefficient=? WHERE id=?",
                (matiere.nom, matiere.coefficient, matiere.id),
            )

    def supprimer(self, matiere_id):
        with self.db.get_connection() as conn:
            conn.execute("DELETE FROM matiere WHERE id=?", (matiere_id,))

    def lister(self):
        with self.db.get_connection() as conn:
            rows = conn.execute("SELECT * FROM matiere ORDER BY nom").fetchall()
        return [Matiere(r["nom"], r["coefficient"], r["id"]) for r in rows]

    def associer_a_classe(self, matiere_id, classe_id, semestre):
        with self.db.get_connection() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO classe_matiere (classe_id, matiere_id, semestre) VALUES (?, ?, ?)",
                (classe_id, matiere_id, semestre),
            )