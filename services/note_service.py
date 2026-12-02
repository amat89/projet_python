from models.note import Note


class NoteService:

    def __init__(self, database):
        self.db = database

    def ajouter(self, note):
        with self.db.get_connection() as conn:
            cur = conn.execute(
                """
                INSERT INTO note (
                    etudiant_id,
                    matiere_id,
                    type_evaluation,
                    valeur,
                    semestre,
                    date_eval
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    note.etudiant_id,
                    note.matiere_id,
                    note.type_evaluation,
                    note.valeur,
                    note.semestre,
                    note.date_eval
                )
            )
            note.id = cur.lastrowid

        return note

    def modifier(self, note):
        with self.db.get_connection() as conn:
            cur = conn.execute(
                """
                UPDATE note
                SET etudiant_id = ?,
                    matiere_id = ?,
                    type_evaluation = ?,
                    valeur = ?,
                    semestre = ?,
                    date_eval = ?
                WHERE id = ?
                """,
                (
                    note.etudiant_id,
                    note.matiere_id,
                    note.type_evaluation,
                    note.valeur,
                    note.semestre,
                    note.date_eval,
                    note.id
                )
            )

            if cur.rowcount == 0:
                raise ValueError("La note à modifier est introuvable.")

    def supprimer(self, note_id):
        with self.db.get_connection() as conn:
            cur = conn.execute(
                "DELETE FROM note WHERE id = ?",
                (note_id,)
            )

            if cur.rowcount == 0:
                raise ValueError("La note à supprimer est introuvable.")

    def lister_par_etudiant(self, etudiant_id):
        with self.db.get_connection() as conn:
            rows = conn.execute(
                """
                SELECT *
                FROM note
                WHERE etudiant_id = ?
                ORDER BY date_eval
                """,
                (etudiant_id,)
            ).fetchall()

        return [
            Note(
                r["etudiant_id"],
                r["matiere_id"],
                r["type_evaluation"],
                r["valeur"],
                r["semestre"],
                r["date_eval"],
                r["id"]
            )
            for r in rows
        ]

    def moyenne_matiere(self, etudiant_id, matiere_id, semestre=None):
        sql = """
            SELECT AVG(valeur)
            FROM note
            WHERE etudiant_id = ? AND matiere_id = ?
        """
        params = [etudiant_id, matiere_id]

        if semestre:
            sql += " AND semestre = ?"
            params.append(semestre)

        with self.db.get_connection() as conn:
            resultat = conn.execute(sql, params).fetchone()[0]

        return round(resultat, 2) if resultat is not None else None

    def moyenne_generale(self, etudiant_id, semestre=None):
        sql = """
            SELECT m.coefficient AS coef, AVG(n.valeur) AS moy
            FROM note n
            JOIN matiere m ON m.id = n.matiere_id
            WHERE n.etudiant_id = ?
        """
        params = [etudiant_id]

        if semestre:
            sql += " AND n.semestre = ?"
            params.append(semestre)

        sql += " GROUP BY m.id"

        with self.db.get_connection() as conn:
            rows = conn.execute(sql, params).fetchall()

        if not rows:
            return None

        total_coef = sum(r["coef"] for r in rows)

        if not total_coef:
            return None

        return round(
            sum(r["moy"] * r["coef"] for r in rows) / total_coef,
            2
        )