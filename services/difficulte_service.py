import pandas as pd
from services.analyse_service import AnalyseService


class DifficulteService:
    """Détection des étudiants en difficulté et recommandations simples."""

    def __init__(self, database, seuil=10, ecart_baisse=1.5, nb_matieres_min=2):
        self.db = database
        self.seuil = seuil                      # moyenne minimale acceptable
        self.ecart_baisse = ecart_baisse        # baisse S1 -> S2 jugée importante
        self.nb_matieres_min = nb_matieres_min  # nb de matières faibles déclenchant l'alerte
        self.analyse = AnalyseService(database, seuil)

    # ---------- 1. Moyenne inférieure au seuil ----------
    def etudiants_sous_seuil(self, semestre=None):
        moy = self.analyse.moyennes_etudiants(semestre)
        return moy[moy["moyenne"] < self.seuil].reset_index(drop=True)

    # ---------- 2. Baisse importante entre S1 et S2 ----------
    def etudiants_en_baisse(self):
        colonnes = ["etudiant_id", "nom", "prenom", "classe",
                    "moyenne_s1", "moyenne_s2", "variation"]
        s1 = self.analyse.moyennes_etudiants(1)
        s2 = self.analyse.moyennes_etudiants(2)
        if s1.empty or s2.empty:
            return pd.DataFrame(columns=colonnes)

        s1 = s1[["etudiant_id", "nom", "prenom", "classe", "moyenne"]].rename(
            columns={"moyenne": "moyenne_s1"})
        s2 = s2[["etudiant_id", "moyenne"]].rename(columns={"moyenne": "moyenne_s2"})
        df = s1.merge(s2, on="etudiant_id")
        df["variation"] = (df["moyenne_s2"] - df["moyenne_s1"]).round(2)
        df = df[df["variation"] <= -self.ecart_baisse]
        return df.sort_values("variation").reset_index(drop=True)[colonnes]

    # ---------- 3. Matières où un étudiant est en difficulté ----------
    def matieres_en_difficulte(self, etudiant_id):
        df = self.analyse.charger_notes()
        df = df[df["etudiant_id"] == etudiant_id]
        if df.empty:
            return pd.DataFrame(columns=["matiere", "moyenne"])
        res = df.groupby("matiere", as_index=False)["valeur"].mean()
        res = res.rename(columns={"valeur": "moyenne"})
        res["moyenne"] = res["moyenne"].round(2)
        return res[res["moyenne"] < self.seuil].sort_values("moyenne").reset_index(drop=True)

    # ---------- 4. Recommandations simples (basées sur des règles) ----------
    def _recommandations(self, moyenne, variation, matieres):
        recos = []
        if moyenne < self.seuil - 3:
            recos.append("Entretien individuel urgent et plan de soutien renforcé.")
        elif moyenne < self.seuil:
            recos.append("Séances de soutien régulières.")
        if variation is not None:
            recos.append("Rencontrer l'étudiant pour identifier la cause de la baisse.")
        if matieres:
            recos.append("Soutien ciblé en : " + ", ".join(matieres) + ".")
        if not recos:
            recos.append("Suivi normal.")
        return recos

    # ---------- 5. Liste des étudiants nécessitant un accompagnement ----------
    def liste_accompagnement(self):
        colonnes = ["etudiant_id", "nom", "prenom", "classe", "moyenne",
                    "motifs", "matieres_faibles", "recommandations"]
        moy = self.analyse.moyennes_etudiants()
        if moy.empty:
            return pd.DataFrame(columns=colonnes)

        # variation S1 -> S2 des étudiants en baisse
        baisses = self.etudiants_en_baisse().set_index("etudiant_id")["variation"].to_dict()

        # matières faibles de chaque étudiant
        notes = self.analyse.charger_notes()
        par_matiere = notes.groupby(["etudiant_id", "matiere"], as_index=False)["valeur"].mean()
        faibles = (par_matiere[par_matiere["valeur"] < self.seuil]
                   .groupby("etudiant_id")["matiere"].apply(list).to_dict())

        lignes = []
        for _, r in moy.iterrows():
            eid = r["etudiant_id"]
            variation = baisses.get(eid)
            matieres = faibles.get(eid, [])

            motifs = []
            if r["moyenne"] < self.seuil:
                motifs.append("moyenne générale insuffisante")
            if variation is not None:
                motifs.append(f"baisse de {abs(variation)} points entre S1 et S2")
            if len(matieres) >= self.nb_matieres_min:
                motifs.append(f"difficultés dans {len(matieres)} matières")

            if motifs:
                lignes.append({
                    "etudiant_id": eid,
                    "nom": r["nom"],
                    "prenom": r["prenom"],
                    "classe": r["classe"],
                    "moyenne": r["moyenne"],
                    "motifs": " ; ".join(motifs),
                    "matieres_faibles": ", ".join(matieres),
                    "recommandations": " ".join(self._recommandations(r["moyenne"], variation, matieres)),
                })
        return pd.DataFrame(lignes, columns=colonnes)