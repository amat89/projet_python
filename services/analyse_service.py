import pandas as pd

SEUIL_REUSSITE = 10


class AnalyseService:
    """Analyses statistiques des résultats avec Pandas."""

    def __init__(self, database, seuil=SEUIL_REUSSITE):
        self.db = database
        self.seuil = seuil

    # ---------- Chargement des données ----------
    def charger_notes(self, semestre=None):
        sql = """
            SELECT n.id AS note_id, n.etudiant_id, e.nom, e.prenom,
                   c.nom AS classe, c.specialite,
                   n.matiere_id, m.nom AS matiere, m.coefficient,
                   n.type_evaluation, n.valeur, n.semestre, n.date_eval
            FROM note n
            JOIN etudiant e ON e.id = n.etudiant_id
            JOIN classe c ON c.id = e.classe_id
            JOIN matiere m ON m.id = n.matiere_id
        """
        params = []
        if semestre:
            sql += " WHERE n.semestre = ?"
            params.append(semestre)
        with self.db.get_connection() as conn:
            return pd.read_sql_query(sql, conn, params=params)

    # ---------- Moyennes et classement ----------
    def moyennes_etudiants(self, semestre=None):
        """Moyenne générale pondérée de chaque étudiant, avec son rang."""
        df = self.charger_notes(semestre)
        colonnes = ["rang", "etudiant_id", "nom", "prenom", "classe", "moyenne"]
        if df.empty:
            return pd.DataFrame(columns=colonnes)

        # 1) moyenne de chaque étudiant dans chaque matière
        par_matiere = df.groupby(
            ["etudiant_id", "nom", "prenom", "classe", "matiere_id", "coefficient"],
            as_index=False,
        )["valeur"].mean()
        par_matiere["pondere"] = par_matiere["valeur"] * par_matiere["coefficient"]

        # 2) moyenne pondérée par les coefficients
        res = par_matiere.groupby(
            ["etudiant_id", "nom", "prenom", "classe"], as_index=False
        ).agg(somme_pond=("pondere", "sum"), somme_coef=("coefficient", "sum"))
        res["moyenne"] = (res["somme_pond"] / res["somme_coef"]).round(2)

        res = res.sort_values("moyenne", ascending=False).reset_index(drop=True)
        res.insert(0, "rang", res.index + 1)
        return res[colonnes]

    def classement(self, semestre=None):
        return self.moyennes_etudiants(semestre)

    def meilleurs(self, n=5, semestre=None):
        return self.moyennes_etudiants(semestre).head(n)

    def plus_faibles(self, n=5, semestre=None):
        return self.moyennes_etudiants(semestre).tail(n).iloc[::-1].reset_index(drop=True)

    # ---------- Statistiques ----------
    def statistiques_notes(self, semestre=None):
        df = self.charger_notes(semestre)
        if df.empty:
            return {}
        v = df["valeur"]
        return {
            "moyenne": round(v.mean(), 2),
            "mediane": round(v.median(), 2),
            "minimum": round(v.min(), 2),
            "maximum": round(v.max(), 2),
        }

    def taux_reussite_echec(self, semestre=None):
        moy = self.moyennes_etudiants(semestre)
        if moy.empty:
            return {"reussite": 0.0, "echec": 0.0}
        reussite = (moy["moyenne"] >= self.seuil).mean() * 100
        return {"reussite": round(reussite, 1), "echec": round(100 - reussite, 1)}

    def stats_par_matiere(self, semestre=None):
        """Moyenne, médiane, min, max et taux d'échec de chaque matière."""
        df = self.charger_notes(semestre)
        if df.empty:
            return pd.DataFrame()
        # moyenne de chaque étudiant dans la matière
        par_etu = df.groupby(["matiere", "etudiant_id"], as_index=False)["valeur"].mean()
        res = par_etu.groupby("matiere")["valeur"].agg(
            moyenne="mean", mediane="median", minimum="min", maximum="max"
        )
        res["taux_echec"] = par_etu.groupby("matiere")["valeur"].apply(
            lambda s: (s < self.seuil).mean() * 100
        )
        return res.round(2).sort_values("taux_echec", ascending=False).reset_index()

    def comparer_classes(self, semestre=None):
        moy = self.moyennes_etudiants(semestre)
        if moy.empty:
            return pd.DataFrame()
        res = moy.groupby("classe")["moyenne"].agg(
            moyenne="mean", mediane="median", minimum="min", maximum="max", effectif="count"
        )
        res["taux_reussite"] = moy.groupby("classe")["moyenne"].apply(
            lambda s: (s >= self.seuil).mean() * 100
        )
        return res.round(2).reset_index()

    # ---------- Suivi d'un étudiant ----------
    def evolution_etudiant(self, etudiant_id):
        """Toutes les notes d'un étudiant dans l'ordre chronologique."""
        df = self.charger_notes()
        df = df[df["etudiant_id"] == etudiant_id]
        return df.sort_values("date_eval")[
            ["date_eval", "matiere", "type_evaluation", "valeur"]
        ].reset_index(drop=True)