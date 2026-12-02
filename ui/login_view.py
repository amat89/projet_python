import customtkinter as ctk


class LoginView(ctk.CTkFrame):
    def __init__(self, parent, auth_service, on_succes):
        super().__init__(parent, fg_color="transparent")
        self.auth = auth_service
        self.on_succes = on_succes

        carte = ctk.CTkFrame(self, corner_radius=12)
        carte.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(carte, text="Student Performance Analyzer",
                     font=ctk.CTkFont(size=22, weight="bold")).pack(padx=40, pady=(30, 5))
        ctk.CTkLabel(carte, text="Connexion", text_color="gray").pack(pady=(0, 20))

        self.entry_login = ctk.CTkEntry(carte, placeholder_text="Identifiant", width=260)
        self.entry_login.pack(pady=6)
        self.entry_mdp = ctk.CTkEntry(carte, placeholder_text="Mot de passe", show="*", width=260)
        self.entry_mdp.pack(pady=6)

        self.label_erreur = ctk.CTkLabel(carte, text="", text_color="red")
        self.label_erreur.pack(pady=(4, 0))

        ctk.CTkButton(carte, text="Se connecter", width=260,
                      command=self.connecter).pack(pady=(10, 30), padx=40)

        self.entry_login.bind("<Return>", lambda e: self.entry_mdp.focus())
        self.entry_mdp.bind("<Return>", lambda e: self.connecter())

    def connecter(self):
        utilisateur = self.auth.authentifier(self.entry_login.get(), self.entry_mdp.get())
        if utilisateur is None:
            self.label_erreur.configure(text="Identifiant ou mot de passe incorrect.")
            self.entry_mdp.delete(0, "end")
            return
        self.on_succes(utilisateur)