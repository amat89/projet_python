from models.etudiant import Etudiant


class EtudiantService:
    def __init__(self, database):
        self.db = database

    def ajouter(self, etudiant):
        with self.db.get_connection() as conn:
            cur = conn.execute(
                "INSERT INTO etudiant (nom, prenom, email, classe_id) VALUES (?, ?, ?, ?)",
                (etudiant.nom, etudiant.prenom, etudiant.email, etudiant.classe_id),
            )
            etudiant.id = cur.lastrowid
        return etudiant

    def modifier(self, etudiant):
        with self.db.get_connection() as conn:
            conn.execute(
                "UPDATE etudiant SET nom=?, prenom=?, email=?, classe_id=? WHERE id=?",
                (etudiant.nom, etudiant.prenom, etudiant.email, etudiant.classe_id, etudiant.id),
            )

    def supprimer(self, etudiant_id):
        with self.db.get_connection() as conn:
            conn.execute("DELETE FROM etudiant WHERE id=?", (etudiant_id,))

    def rechercher(self, texte):
        with self.db.get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM etudiant WHERE CAST(id AS TEXT)=? OR nom LIKE ? OR prenom LIKE ?",
                (texte, f"%{texte}%", f"%{texte}%"),
            ).fetchall()
        return [Etudiant(r["nom"], r["prenom"], r["classe_id"], r["email"], r["id"]) for r in rows]

    def lister(self):
        with self.db.get_connection() as conn:
            rows = conn.execute("SELECT * FROM etudiant ORDER BY nom").fetchall()
        return [Etudiant(r["nom"], r["prenom"], r["classe_id"], r["email"], r["id"]) for r in rows]