import tkinter as tk
from tkinter import ttk, messagebox
from models import TIPURI, Recenzie, Validator


class FereastraLogin(tk.Frame):
    def __init__(self, parinte, api, la_logare):
        super().__init__(parinte, padx=20, pady=20)
        self.api = api
        self.la_logare = la_logare

        tk.Label(self, text="Username:").grid(row=0, column=0, sticky="w")
        self.entry_user = tk.Entry(self, width=30)
        self.entry_user.grid(row=0, column=1, pady=5)

        tk.Label(self, text="Parolă:").grid(row=1, column=0, sticky="w")
        self.entry_parola = tk.Entry(self, width=30, show="*")
        self.entry_parola.grid(row=1, column=1, pady=5)

        tk.Button(self, text="Login", width=12, command=self.login).grid(row=2, column=0, pady=15)
        tk.Button(self, text="Register", width=12, command=self.register).grid(row=2, column=1, pady=15)

    def login(self):
        username = self.entry_user.get().strip()
        parola = self.entry_parola.get()
        if self.api.login(username, parola):
            self.la_logare(username)
        else:
            messagebox.showerror("Eroare", "Username sau parolă greșită.")

    def register(self):
        username = self.entry_user.get().strip()
        parola = self.entry_parola.get()
        erori = Validator.valideaza_cont(username, parola)
        if erori:
            messagebox.showerror("Eroare", "\n".join(erori))
        elif not self.api.register(username, parola):
            messagebox.showerror("Eroare", "Username-ul există deja.")
        else:
            messagebox.showinfo("Succes", "Contul a fost creat!")
            self.la_logare(username)


class FormularRecenzie(tk.Frame):
    def __init__(self, parinte, api, username, la_delogare):
        super().__init__(parinte, padx=20, pady=20)
        self.api = api
        self.username = username

        tk.Label(self, text=f"Utilizator: {username}").grid(row=0, column=0, sticky="w")
        tk.Button(self, text="Logout", command=la_delogare).grid(row=0, column=1, sticky="e")

        tk.Label(self, text="Tip Media:").grid(row=1, column=0, sticky="w")
        self.combo_tip = ttk.Combobox(self, values=TIPURI, state="readonly")
        self.combo_tip.grid(row=1, column=1, pady=5)
        self.combo_tip.set("Selectați tipul")

        tk.Label(self, text="Titlu:").grid(row=2, column=0, sticky="w")
        self.entry_titlu = tk.Entry(self, width=30)
        self.entry_titlu.grid(row=2, column=1, pady=5)

        tk.Label(self, text="Realizat de:").grid(row=3, column=0, sticky="w")
        self.entry_made_by = tk.Entry(self, width=30)
        self.entry_made_by.grid(row=3, column=1, pady=5)

        tk.Label(self, text="Rating (1-5):").grid(row=4, column=0, sticky="w")
        self.spin_rating = tk.Spinbox(self, from_=1, to=5, width=5)
        self.spin_rating.grid(row=4, column=1, sticky="w", pady=5)

        tk.Label(self, text="Review (opțional):").grid(row=5, column=0, sticky="nw")
        self.text_review = tk.Text(self, width=30, height=5)
        self.text_review.grid(row=5, column=1, pady=5)

        tk.Button(self, text="Salvează Recenzia", command=self.salveaza).grid(
            row=6, column=0, columnspan=2, pady=15)

    def salveaza(self):
        tip = self.combo_tip.get()
        titlu = self.entry_titlu.get()
        made_by = self.entry_made_by.get()
        try:
            rating = int(self.spin_rating.get())
        except ValueError:
            rating = 0
        review = self.text_review.get("1.0", tk.END).strip()

        erori = Validator.valideaza_recenzie(tip, titlu, rating, made_by, review)
        if erori:
            messagebox.showerror("Eroare", "\n".join(erori))
        else:
            recenzie = Recenzie(tip, titlu, rating, made_by=made_by, text=review)
            self.api.salveaza_recenzie(self.username, recenzie)
            messagebox.showinfo("Succes", "Recenzia a fost salvată cu succes!")
