
import pandas as pd


class AnalyseService:
    """Analyse des résultats scolaires."""

    def __init__(self, database):
        self.db = database

    def charger_notes(self):
        with self.db.get_connection() as conn:
            df = pd.read_sql_query("""
                SELECT
                    e.id AS etudiant_id,
                    e.nom,
                    e.prenom,
                    c.nom AS classe,
                    m.nom AS matiere,
                    m.coefficient,
                    n.type_evaluation,
                    n.valeur,
                    n.semestre,
                    n.date_eval
                FROM note n
                JOIN etudiant e ON e.id = n.etudiant_id
                JOIN classe c ON c.id = e.classe_id
                JOIN matiere m ON m.id = n.matiere_id
            """, conn)
        return df

    def moyennes_etudiants(self, semestre=None):
        df = self.charger_notes()

        if semestre is not None:
            df = df[df["semestre"] == semestre]

        if df.empty:
            return pd.DataFrame(columns=[
                "etudiant_id", "nom", "prenom", "classe", "moyenne"
            ])

        df_matiere = df.groupby(
            ["etudiant_id", "nom", "prenom", "classe",
             "matiere", "coefficient"],
            as_index=False
        )["valeur"].mean()

        df_matiere["ponderee"] = (
            df_matiere["valeur"] * df_matiere["coefficient"]
        )

        resultat = df_matiere.groupby(
            ["etudiant_id", "nom", "prenom", "classe"],
            as_index=False
        ).agg(
            total=("ponderee", "sum"),
            coefficients=("coefficient", "sum")
        )

        resultat["moyenne"] = (
            resultat["total"] / resultat["coefficients"]
        ).round(2)

        resultat = resultat.drop(
            columns=["total", "coefficients"]
        )

        return resultat.sort_values(
            "moyenne", ascending=False
        ).reset_index(drop=True)

    def moyenne_classe(self, classe, semestre=None):
        df = self.moyennes_etudiants(semestre)
        df = df[df["classe"] == classe]

        if df.empty:
            return None

        return round(df["moyenne"].mean(), 2)

    def classement(self, classe=None, semestre=None):
        df = self.moyennes_etudiants(semestre)

        if classe:
            df = df[df["classe"] == classe]

        df = df.sort_values(
            "moyenne", ascending=False
        ).reset_index(drop=True)

        df.insert(0, "rang", range(1, len(df) + 1))

        return df

    def statistiques_generales(self, semestre=None):
        df = self.moyennes_etudiants(semestre)

        if df.empty:
            return {
                "effectif": 0,
                "moyenne_generale": 0,
                "meilleure_moyenne": 0,
                "plus_faible_moyenne": 0,
                "reussite": 0
            }

        return {
            "effectif": len(df),
            "moyenne_generale": round(df["moyenne"].mean(), 2),
            "meilleure_moyenne": df["moyenne"].max(),
            "plus_faible_moyenne": df["moyenne"].min(),
            "reussite": round(
                (df["moyenne"] >= 10).mean() * 100, 2
            )
        }
