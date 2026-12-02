
from services.analyse_service import AnalyseService


class DifficulteService:

    def __init__(self, database):
        self.db = database
        self.analyse = AnalyseService(database)

    def etudiants_en_difficulte(self, semestre=None):
        df = self.analyse.moyennes_etudiants(semestre)

        if df.empty:
            return df

        return df[df["moyenne"] < 10].copy().reset_index(drop=True)

    def etudiants_excellents(self, semestre=None):
        df = self.analyse.moyennes_etudiants(semestre)

        if df.empty:
            return df

        return df[df["moyenne"] >= 16].copy().reset_index(drop=True)

    def matieres_difficiles(self, semestre=None):
        notes = self.analyse.charger_notes()

        if semestre is not None:
            notes = notes[notes["semestre"] == semestre]

        if notes.empty:
            return notes

        resultat = notes.groupby("matiere").agg(
            moyenne=("valeur", "mean"),
            nombre_notes=("valeur", "count")
        ).reset_index()

        resultat["moyenne"] = resultat["moyenne"].round(2)

        return resultat.sort_values(
            "moyenne"
        ).reset_index(drop=True)

    def recommandations(self, etudiant_id):
        notes = self.analyse.charger_notes()

        notes = notes[notes["etudiant_id"] == etudiant_id]

        if notes.empty:
            return ["Aucune note disponible pour cet étudiant."]

        moyennes = notes.groupby("matiere")["valeur"].mean()

        recommandations = []

        for matiere, moyenne in moyennes.items():
            if moyenne < 10:
                recommandations.append(
                    f"Renforcement nécessaire en {matiere}."
                )
            elif moyenne < 12:
                recommandations.append(
                    f"Des efforts supplémentaires sont conseillés en {matiere}."
                )

        if not recommandations:
            recommandations.append(
                "Bon travail ! Continuez à maintenir ce niveau."
            )

        return recommandations
