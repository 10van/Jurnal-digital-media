import tkinter as tk
from tkinter import ttk, messagebox
from models import TIPURI, MAX_CUVINTE, MAX_CARACTERE, Recenzie, Validator
from tema import Tema
from componente import (Imagini, Buton, Eticheta, Camp, ZonaText, SelectorTip, SelectorStele,
                        SelectorImagine, CardStatistica, Logo, Avatar, Notificare, PanouLogin)


class FereastraLogin(tk.Frame):
    def __init__(self, parinte, api, la_logare):
        super().__init__(parinte, bg=Tema.FUNDAL)
        self.api = api
        self.la_logare = la_logare

        self.columnconfigure(0, weight=1, uniform="jumatate")
        self.columnconfigure(1, weight=1, uniform="jumatate")
        self.rowconfigure(0, weight=1)

        PanouLogin(self).grid(row=0, column=0, sticky="nsew")

        dreapta = tk.Frame(self, bg=Tema.CARD)
        dreapta.grid(row=0, column=1, sticky="nsew")
        card = tk.Frame(dreapta, bg=Tema.CARD)
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(card, text="Bine ai venit", bg=Tema.CARD, fg=Tema.TEXT,
                 font=Tema.font(28, True)).pack(anchor="w")
        tk.Label(card, text="Autentifică-te sau creează un cont nou.", bg=Tema.CARD,
                 fg=Tema.TEXT_SECUNDAR, font=Tema.font(11)).pack(anchor="w", pady=(Tema.px(4), Tema.px(32)))

        self.camp_user = Camp(card, "Username")
        self.camp_user.pack(fill="x", pady=(0, Tema.px(16)))
        self.camp_parola = Camp(card, "Parolă", ascuns=True)
        self.camp_parola.pack(fill="x")

        self.arata_parola = tk.BooleanVar()
        tk.Checkbutton(card, text="Afișează parola", variable=self.arata_parola,
                       command=self.schimba_vizibilitate, bg=Tema.CARD, fg=Tema.TEXT_SECUNDAR,
                       activebackground=Tema.CARD, activeforeground=Tema.TEXT, selectcolor=Tema.FUNDAL,
                       font=Tema.font(10), bd=0, highlightthickness=0, cursor="hand2").pack(
            anchor="w", pady=(Tema.px(10), 0))

        self.eroare = tk.Label(card, text="", bg=Tema.CARD, fg=Tema.PERICOL, font=Tema.font(10),
                               justify="left", wraplength=Tema.px(380))
        self.eroare.pack(anchor="w", pady=(Tema.px(8), 0))

        Buton(card, "Autentificare", self.login).pack(fill="x", pady=(Tema.px(8), Tema.px(10)))
        Buton(card, "Creează cont", self.register, stil="secundar").pack(fill="x")

        self.camp_user.entry.bind("<Return>", lambda e: self.login())
        self.camp_parola.entry.bind("<Return>", lambda e: self.login())
        self.camp_user.entry.focus_set()

    def schimba_vizibilitate(self):
        if self.arata_parola.get():
            self.camp_parola.entry.config(show="")
        else:
            self.camp_parola.entry.config(show="•")

    def intra(self, username, mesaj):
        fereastra = self.winfo_toplevel()
        self.la_logare(username)
        Notificare(fereastra, mesaj)

    def login(self):
        username = self.camp_user.get().strip()
        parola = self.camp_parola.get()
        if self.api.login(username, parola):
            self.intra(username, f"Bine ai revenit, {username}!")
        else:
            self.eroare.config(text="Username sau parolă incorectă.")

    def register(self):
        username = self.camp_user.get().strip()
        parola = self.camp_parola.get()
        erori = Validator.valideaza_cont(username, parola)
        if erori:
            self.eroare.config(text="\n".join(erori))
        elif not self.api.register(username, parola):
            self.eroare.config(text="Acest username este deja folosit.")
        else:
            self.intra(username, "Contul a fost creat cu succes")


class EcranPrincipal(tk.Frame):
    COLOANE = {
        "tip": ("TIP", 55),
        "titlu": ("TITLU", 120),
        "made_by": ("REALIZAT DE", 110),
        "rating": ("RATING", 65),
        "text": ("REVIEW", 140),
        "data_salvare": ("DATA", 90),
    }

    def __init__(self, parinte, api, username, la_delogare):
        super().__init__(parinte, bg=Tema.FUNDAL, padx=Tema.px(24), pady=Tema.px(16))
        self.api = api
        self.username = username
        self.recenzii = []
        self.miniaturi = []
        self.imagine_detaliu = None
        self.marime_miniatura = Tema.px(46)
        self.marime_detaliu = Tema.px(120)
        self.coloana_sortare = "data_salvare"
        self.descrescator = True

        self.construieste_antet(la_delogare)

        corp = tk.Frame(self, bg=Tema.FUNDAL)
        corp.pack(fill="both", expand=True, pady=(Tema.px(14), 0))
        corp.columnconfigure(1, weight=1)
        corp.rowconfigure(0, weight=1)

        self.construieste_formular(corp)
        self.construieste_lista(corp)
        self.incarca_tabel()

    def card(self, parinte):
        return tk.Frame(parinte, bg=Tema.CARD, padx=Tema.px(22), pady=Tema.px(18), highlightthickness=1,
                        highlightbackground=Tema.CHENAR)

    def titlu_card(self, parinte, titlu, subtitlu):
        tk.Label(parinte, text=titlu, bg=Tema.CARD, fg=Tema.TEXT,
                 font=Tema.font(16, True)).pack(anchor="w")
        tk.Label(parinte, text=subtitlu, bg=Tema.CARD, fg=Tema.TEXT_SECUNDAR,
                 font=Tema.font(10)).pack(anchor="w", pady=(0, Tema.px(12)))

    def construieste_antet(self, la_delogare):
        antet = tk.Frame(self, bg=Tema.FUNDAL)
        antet.pack(fill="x")

        Logo(antet).pack(side="left")
        tk.Label(antet, text="Jurnal Digital Media", bg=Tema.FUNDAL, fg=Tema.TEXT,
                 font=Tema.font(16, True)).pack(side="left", padx=(Tema.px(12), 0))

        Buton(antet, "Deconectare", la_delogare, stil="secundar", marime=10).pack(side="right")
        tk.Label(antet, text=self.username, bg=Tema.FUNDAL, fg=Tema.TEXT,
                 font=Tema.font(11, True)).pack(side="right", padx=(Tema.px(10), Tema.px(20)))
        Avatar(antet, self.username).pack(side="right")

    def construieste_formular(self, parinte):
        card = self.card(parinte)
        card.grid(row=0, column=0, sticky="nsew", padx=(0, Tema.px(20)))
        self.titlu_card(card, "Recenzie nouă", "Adaugă ceva ce ai văzut, citit sau jucat")

        Buton(card, "Salvează recenzia", self.salveaza).pack(side="bottom", fill="x", pady=(Tema.px(12), 0))

        Eticheta(card, "Tip media").pack(anchor="w", pady=(0, Tema.px(6)))
        self.selector_tip = SelectorTip(card, TIPURI)
        self.selector_tip.pack(anchor="w", pady=(0, Tema.px(12)))

        rand = tk.Frame(card, bg=Tema.CARD)
        rand.pack(fill="x", pady=(0, Tema.px(10)))
        rand.columnconfigure(0, weight=1, uniform="camp")
        rand.columnconfigure(1, weight=1, uniform="camp")
        self.camp_titlu = Camp(rand, "Titlu", latime=14)
        self.camp_titlu.grid(row=0, column=0, sticky="ew", padx=(0, Tema.px(6)))
        self.camp_made_by = Camp(rand, "Realizat de", latime=14)
        self.camp_made_by.grid(row=0, column=1, sticky="ew", padx=(Tema.px(6), 0))

        Eticheta(card, "Rating").pack(anchor="w")
        self.selector_stele = SelectorStele(card)
        self.selector_stele.pack(anchor="w", pady=(0, Tema.px(8)))

        Eticheta(card, "Imagine (opțional)").pack(anchor="w", pady=(0, Tema.px(6)))
        self.selector_imagine = SelectorImagine(card)
        self.selector_imagine.pack(anchor="w", pady=(0, Tema.px(10)))

        self.zona_review = ZonaText(card, "Review (opțional)", MAX_CUVINTE, MAX_CARACTERE)
        self.zona_review.pack(fill="both", expand=True)

    def construieste_lista(self, parinte):
        card = self.card(parinte)
        card.grid(row=0, column=1, sticky="nsew")
        self.titlu_card(card, "Recenziile mele", "Apasă pe titlul unei coloane pentru sortare")

        statistici = tk.Frame(card, bg=Tema.CARD)
        statistici.pack(fill="x", pady=(0, Tema.px(16)))
        self.stat_total = CardStatistica(statistici, "Total recenzii", "#059669", "#0f766e")
        self.stat_medie = CardStatistica(statistici, "Rating mediu", "#2563eb", "#1e40af")
        self.stat_tip = CardStatistica(statistici, "Categorie preferată", "#0891b2", "#4f46e5")
        for i, stat in enumerate([self.stat_total, self.stat_medie, self.stat_tip]):
            statistici.columnconfigure(i, weight=1, uniform="stat")
            stat.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else Tema.px(12), 0))

        self.construieste_detalii(card)

        zona_tabel = tk.Frame(card, bg=Tema.CARD)
        zona_tabel.pack(fill="both", expand=True)

        self.tabel = ttk.Treeview(zona_tabel, columns=list(self.COLOANE), show="tree headings", height=5)
        self.tabel.column("#0", width=self.marime_miniatura + Tema.px(24), minwidth=self.marime_miniatura + Tema.px(24),
                          stretch=False, anchor="center")
        for cheie, (nume, latime) in self.COLOANE.items():
            self.tabel.heading(cheie, text=nume, anchor="w", command=lambda c=cheie: self.sorteaza(c))
            self.tabel.column(cheie, width=Tema.px(40), minwidth=Tema.px(30), stretch=False, anchor="w")
        self.tabel.tag_configure("par", background=Tema.CARD_DESCHIS)
        self.tabel.tag_configure("impar", background=Tema.CARD)
        self.tabel.bind("<<TreeviewSelect>>", lambda e: self.arata_detalii())
        self.tabel.bind("<Configure>", self.potriveste_coloane)

        bara = ttk.Scrollbar(zona_tabel, orient="vertical", command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=bara.set)
        bara.pack(side="right", fill="y")
        self.tabel.pack(side="left", fill="both", expand=True)

        self.gol = tk.Label(zona_tabel, text="Nu ai încă nicio recenzie.\nAdaugă prima recenzie din panoul din stânga.",
                            bg=Tema.CARD, fg=Tema.TEXT_SECUNDAR, font=Tema.font(12))

    def potriveste_coloane(self, event):
        disponibil = event.width - self.marime_miniatura - Tema.px(28)
        total = sum(latime for nume, latime in self.COLOANE.values())
        for cheie, (nume, latime) in self.COLOANE.items():
            self.tabel.column(cheie, width=max(Tema.px(30), int(disponibil * latime / total)))

    def construieste_detalii(self, parinte):
        detalii = tk.Frame(parinte, bg=Tema.CARD_DESCHIS, padx=Tema.px(16), pady=Tema.px(14))
        detalii.pack(side="bottom", fill="x", pady=(Tema.px(14), 0))

        self.detaliu_poza = tk.Label(detalii, bg=Tema.CARD_DESCHIS, bd=0)
        self.detaliu_poza.pack(side="left", anchor="n")

        text = tk.Frame(detalii, bg=Tema.CARD_DESCHIS)
        text.pack(side="left", fill="both", expand=True, padx=(Tema.px(16), 0))
        self.detaliu_titlu = tk.Label(text, text="", bg=Tema.CARD_DESCHIS, fg=Tema.TEXT,
                                      font=Tema.font(16, True), anchor="w", justify="left")
        self.detaliu_titlu.pack(anchor="w", fill="x")
        self.detaliu_meta = tk.Label(text, text="", bg=Tema.CARD_DESCHIS, fg=Tema.CYAN,
                                     font=Tema.font(10, True), anchor="w", justify="left")
        self.detaliu_meta.pack(anchor="w", fill="x", pady=(Tema.px(2), Tema.px(8)))
        self.detaliu_text = tk.Label(text, text="", bg=Tema.CARD_DESCHIS, fg=Tema.TEXT_SECUNDAR,
                                     font=Tema.font(10), anchor="nw", justify="left",
                                     wraplength=Tema.px(560))
        self.detaliu_text.pack(anchor="w", fill="both", expand=True)

        Buton(detalii, "Șterge", self.sterge, stil="pericol", marime=10).pack(side="right", anchor="s")
        self.goleste_detalii()

    def goleste_detalii(self):
        self.imagine_detaliu = Imagini.gol(self.marime_detaliu, 14)
        self.detaliu_poza.config(image=self.imagine_detaliu)
        self.detaliu_titlu.config(text="Nicio recenzie selectată")
        self.detaliu_meta.config(text="Selectează o recenzie din tabel pentru a vedea detaliile.")
        self.detaliu_text.config(text="")

    def poza_recenzie(self, recenzie, marime, raza):
        poza = Imagini.patrat(self.api.cale_imagine(recenzie.get("cale_imagine", "")), marime, raza)
        if poza is None:
            poza = Imagini.tip(recenzie.get("tip", ""), marime, raza)
        return poza

    def arata_detalii(self):
        selectate = self.tabel.selection()
        if not selectate:
            self.goleste_detalii()
            return
        recenzie = self.recenzii[int(selectate[0])]
        self.imagine_detaliu = self.poza_recenzie(recenzie, self.marime_detaliu, 14)
        self.detaliu_poza.config(image=self.imagine_detaliu)
        rating = recenzie.get("rating", 0)
        parti = [recenzie.get("tip", ""), recenzie.get("made_by", ""), "★" * rating + "☆" * (5 - rating),
                 recenzie.get("data_salvare", "")]
        self.detaliu_titlu.config(text=recenzie.get("titlu", ""))
        self.detaliu_meta.config(text="  ·  ".join(p for p in parti if p))
        self.detaliu_text.config(text=recenzie.get("text", "") or "Fără review.")

    def incarca_tabel(self):
        self.recenzii = self.api.incarca_recenzii(self.username)
        self.afiseaza_tabel()
        self.actualizeaza_statistici()
        self.goleste_detalii()

    def actualizeaza_statistici(self):
        total = len(self.recenzii)
        self.stat_total.seteaza(str(total))
        if total == 0:
            self.stat_medie.seteaza("-")
            self.stat_tip.seteaza("-")
            return
        medie = sum(r.get("rating", 0) for r in self.recenzii) / total
        self.stat_medie.seteaza(f"{medie:.1f} ★")
        tipuri = [r.get("tip", "") for r in self.recenzii]
        self.stat_tip.seteaza(max(TIPURI, key=tipuri.count))

    def valoare_sortare(self, recenzie):
        if self.coloana_sortare == "rating":
            return recenzie.get("rating", 0)
        return str(recenzie.get(self.coloana_sortare, "")).lower()

    def sorteaza(self, coloana):
        if coloana == self.coloana_sortare:
            self.descrescator = not self.descrescator
        else:
            self.coloana_sortare = coloana
            self.descrescator = False
        self.afiseaza_tabel()
        self.goleste_detalii()

    def valori_rand(self, recenzie):
        rating = recenzie.get("rating", 0)
        text = recenzie.get("text", "")
        if len(text) > 40:
            text = text[:40] + "…"
        return [
            recenzie.get("tip", ""),
            recenzie.get("titlu", ""),
            recenzie.get("made_by", ""),
            f"★ {rating}",
            text,
            recenzie.get("data_salvare", "")[:10],
        ]

    def afiseaza_tabel(self):
        self.recenzii.sort(key=self.valoare_sortare, reverse=self.descrescator)

        for cheie, (nume, latime) in self.COLOANE.items():
            if cheie == self.coloana_sortare:
                sageata = "  ↓" if self.descrescator else "  ↑"
                self.tabel.heading(cheie, text=nume + sageata)
            else:
                self.tabel.heading(cheie, text=nume)

        for rand in self.tabel.get_children():
            self.tabel.delete(rand)
        self.miniaturi = []
        for i, recenzie in enumerate(self.recenzii):
            poza = self.poza_recenzie(recenzie, self.marime_miniatura, 10)
            self.miniaturi.append(poza)
            eticheta = "par" if i % 2 == 0 else "impar"
            self.tabel.insert("", tk.END, iid=str(i), image=poza, values=self.valori_rand(recenzie),
                              tags=(eticheta,))

        if self.recenzii:
            self.gol.place_forget()
        else:
            self.gol.place(relx=0.5, rely=0.55, anchor="center")

    def goleste_formular(self):
        self.selector_tip.goleste()
        self.camp_titlu.goleste()
        self.camp_made_by.goleste()
        self.selector_stele.goleste()
        self.selector_imagine.goleste()
        self.zona_review.goleste()

    def salveaza(self):
        tip = self.selector_tip.get()
        titlu = self.camp_titlu.get()
        made_by = self.camp_made_by.get()
        rating = self.selector_stele.get()
        review = self.zona_review.get()

        erori = Validator.valideaza_recenzie(tip, titlu, rating, made_by, review)
        if erori:
            Notificare(self.winfo_toplevel(), "  ·  ".join(erori), "#ef4444", "#b91c1c")
            return

        recenzie = Recenzie(tip, titlu, rating, made_by=made_by, text=review)
        self.api.salveaza_recenzie(self.username, recenzie, self.selector_imagine.get())
        self.goleste_formular()
        self.incarca_tabel()
        Notificare(self.winfo_toplevel(), "Recenzia a fost salvată")

    def sterge(self):
        selectate = self.tabel.selection()
        if not selectate:
            Notificare(self.winfo_toplevel(), "Selectează mai întâi o recenzie", "#2563eb", "#4f46e5")
            return
        if not messagebox.askyesno("Ștergere", f"Sigur vrei să ștergi {len(selectate)} recenzie/recenzii?"):
            return
        for iid in selectate:
            self.api.sterge_recenzie(self.username, self.recenzii[int(iid)])
        self.incarca_tabel()
        Notificare(self.winfo_toplevel(), "Recenzia a fost ștearsă", "#ef4444", "#b91c1c")
