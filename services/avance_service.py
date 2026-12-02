import pandas as pd
from services.analyse_service import AnalyseService

# (borne minimale, nom de la catégorie), du meilleur au plus faible
CATEGORIES = [(16, "excellent"), (14, "bon"), (10, "moyen"), (0, "faible")]
ORDRE_CATEGORIES = ["excellent", "bon", "moyen", "faible"]


class AvanceService:
    """Fonctionnalités avancées : comparaison, classification, anomalies."""

    def __init__(self, database, seuil_anomalie=2.0):
        self.db = database
        self.analyse = AnalyseService(database)
        self.seuil_anomalie = seuil_anomalie  # nb d'écarts-types pour parler d'anomalie

    # ---------- 1. Classification automatique ----------
    @staticmethod
    def categorie(moyenne):
        for borne, nom in CATEGORIES:
            if moyenne >= borne:
                return nom
        return "faible"

    def classification(self, semestre=None):
        """Moyenne de chaque étudiant + sa catégorie."""
        moy = self.analyse.moyennes_etudiants(semestre).copy()
        moy["categorie"] = moy["moyenne"].apply(self.categorie)
        return moy

    def repartition_categories(self, semestre=None):
        """Nombre d'étudiants par catégorie."""
        df = self.classification(semestre)
        return df["categorie"].value_counts().reindex(ORDRE_CATEGORIES, fill_value=0)

    # ---------- 2. Comparaison intelligente ----------
    def comparaison_intelligente(self, etudiant_id):
        """Compare un étudiant à la moyenne de sa classe."""
        notes = self.analyse.charger_notes()
        etu = notes[notes["etudiant_id"] == etudiant_id]
        if etu.empty:
            return None

        classe = etu["classe"].iloc[0]
        notes_classe = notes[notes["classe"] == classe]

        # détail par matière
        comp = pd.DataFrame({
            "moyenne_etudiant": etu.groupby("matiere")["valeur"].mean(),
            "moyenne_classe": notes_classe.groupby("matiere")["valeur"].mean(),
        }).round(2)
        comp["ecart"] = (comp["moyenne_etudiant"] - comp["moyenne_classe"]).round(2)
        comp["position"] = comp["ecart"].apply(
            lambda e: "au-dessus" if e > 0.5 else ("en dessous" if e < -0.5 else "dans la moyenne")
        )

        # vue d'ensemble
        moy = self.analyse.moyennes_etudiants()
        moy_classe = moy[moy["classe"] == classe]
        ligne = moy_classe[moy_classe["etudiant_id"] == etudiant_id].iloc[0]
        rang = int((moy_classe["moyenne"] > ligne["moyenne"]).sum()) + 1

        return {
            "classe": classe,
            "moyenne_etudiant": float(ligne["moyenne"]),
            "moyenne_classe": round(float(moy_classe["moyenne"].mean()), 2),
            "rang_classe": rang,
            "effectif": len(moy_classe),
            "details": comp.reset_index(),
        }

    # ---------- 3. Détection des anomalies ----------
    def detecter_anomalies(self):
        """Notes très éloignées de la moyenne habituelle de l'étudiant (z-score)."""
        colonnes = ["nom", "prenom", "matiere", "type_evaluation", "date_eval",
                    "valeur", "moyenne_etudiant", "z_score"]
        df = self.analyse.charger_notes()
        if df.empty:
            return pd.DataFrame(columns=colonnes)

        g = df.groupby("etudiant_id")["valeur"]
        df["moyenne_etudiant"] = g.transform("mean").round(2)
        df["ecart_type"] = g.transform("std")
        df = df[df["ecart_type"] > 0].copy()   # évite la division par zéro
        df["z_score"] = ((df["valeur"] - df["moyenne_etudiant"]) / df["ecart_type"]).round(2)

        anomalies = df[df["z_score"].abs() >= self.seuil_anomalie]
        anomalies = anomalies.sort_values("z_score", key=lambda s: s.abs(), ascending=False)
        return anomalies[colonnes].reset_index(drop=True)