import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from models import TIPURI, valideaza, Recenzie
from storage import (salveaza_recenzie, incarca_recenzii, sterge_recenzie,
                     seteaza_imagine, cale_absoluta_imagine)

# Pillow (pip install pillow) permite JPG și redimensionare frumoasă.
# Fără el, tkinter afișează doar PNG și GIF.
try:
    from PIL import Image, ImageTk
    ARE_PILLOW = True
except ImportError:
    ARE_PILLOW = False

TIPURI_FISIERE = [("Imagini", "*.png *.jpg *.jpeg *.gif"), ("Toate fișierele", "*.*")]
MARIME_MINIATURA = (160, 120)


def incarca_miniatura(cale):
    """Întoarce o imagine mică pentru afișare, sau None dacă nu se poate deschide."""
    try:
        if ARE_PILLOW:
            img = Image.open(cale)
            img.thumbnail(MARIME_MINIATURA)
            return ImageTk.PhotoImage(img)
        img = tk.PhotoImage(file=cale)  # doar PNG / GIF
        factor = max(1, -(-img.width() // MARIME_MINIATURA[0]), -(-img.height() // MARIME_MINIATURA[1]))
        return img.subsample(factor)
    except Exception:
        return None


def alege_imagine():
    """Deschide fereastra de alegere fișier. Întoarce calea sau "" dacă anulezi."""
    return filedialog.askopenfilename(title="Alege o imagine", filetypes=TIPURI_FISIERE)


def creare_formular(parinte, la_salvat=None):
    """la_salvat = funcție apelată după o salvare reușită (ex: reîncarcă lista)."""
    frame = tk.Frame(parinte, padx=20, pady=20)

    # Rând 0 - Tip
    tk.Label(frame, text="Tip Media:").grid(row=0, column=0, sticky="w")
    combo_tip = ttk.Combobox(frame, values=TIPURI, state="readonly")
    combo_tip.grid(row=0, column=1, pady=5, sticky="w")
    combo_tip.set("Selectați tipul")

    # Rând 1 - Titlu
    tk.Label(frame, text="Titlu:").grid(row=1, column=0, sticky="w")
    entry_titlu = tk.Entry(frame, width=30)
    entry_titlu.grid(row=1, column=1, pady=5, sticky="w")

    # Rând 2 - Realizat de
    tk.Label(frame, text="Realizat de:").grid(row=2, column=0, sticky="w")
    entry_made_by = tk.Entry(frame, width=30)
    entry_made_by.grid(row=2, column=1, pady=5, sticky="w")

    # Rând 3 - Rating
    tk.Label(frame, text="Rating (1-5):").grid(row=3, column=0, sticky="w")
    spin_rating = tk.Spinbox(frame, from_=1, to=5, width=5)
    spin_rating.grid(row=3, column=1, sticky="w", pady=5)

    # Rând 4 - Review
    tk.Label(frame, text="Review (opțional):").grid(row=4, column=0, sticky="nw")
    text_review = tk.Text(frame, width=30, height=5)
    text_review.grid(row=4, column=1, pady=5, sticky="w")

    # Rând 5 - Imagine
    cale_imagine = tk.StringVar(value="")  # calea aleasă de pe calculator
    tk.Label(frame, text="Imagine (opțional):").grid(row=5, column=0, sticky="w")
    rand_imagine = tk.Frame(frame)
    rand_imagine.grid(row=5, column=1, sticky="w", pady=5)
    eticheta_fisier = tk.Label(rand_imagine, text="nicio imagine", fg="gray")

    def la_alegere_imagine():
        cale = alege_imagine()
        if cale:
            cale_imagine.set(cale)
            eticheta_fisier.config(text=os.path.basename(cale), fg="black")

    def la_scoatere_imagine():
        cale_imagine.set("")
        eticheta_fisier.config(text="nicio imagine", fg="gray")

    tk.Button(rand_imagine, text="Alege...", command=la_alegere_imagine).pack(side="left")
    tk.Button(rand_imagine, text="✕", command=la_scoatere_imagine).pack(side="left", padx=3)
    eticheta_fisier.pack(side="left", padx=5)

    def goleste_formular():
        combo_tip.set("Selectați tipul")
        entry_titlu.delete(0, tk.END)
        entry_made_by.delete(0, tk.END)
        spin_rating.delete(0, tk.END)
        spin_rating.insert(0, "1")
        text_review.delete("1.0", tk.END)
        la_scoatere_imagine()

    def la_salvare():
        tip = combo_tip.get()
        titlu = entry_titlu.get()
        made_by = entry_made_by.get()
        try:
            rating = int(spin_rating.get())
        except ValueError:
            rating = 0
        review = text_review.get("1.0", tk.END).strip()
        imagine = cale_imagine.get()

        erori = valideaza(tip, titlu, rating, made_by, review, imagine)

        if erori:
            messagebox.showerror("Eroare", "\n".join(erori))
        else:
            recenzie_noua = Recenzie(tip, titlu, rating, made_by=made_by, text=review,
                                     cale_imagine=imagine)
            salveaza_recenzie(recenzie_noua)
            messagebox.showinfo("Succes", "Recenzia a fost salvată cu succes!")
            goleste_formular()
            if la_salvat:
                la_salvat()

    # Rând 6 - Buton
    tk.Button(frame, text="Salvează Recenzia", command=la_salvare).grid(
        row=6, column=0, columnspan=2, pady=15)
    return frame


def creare_lista(parinte):
    """Tab-ul cu recenziile salvate. Întoarce (frame, functia_de_reincarcare)."""
    frame = tk.Frame(parinte, padx=10, pady=10)

    # Rândul de filtrare: ce tip de recenzii se văd
    filtru = tk.Frame(frame)
    filtru.grid(row=0, column=0, columnspan=2, sticky="we", pady=(0, 6))
    tk.Label(filtru, text="Arată:").pack(side="left")
    combo_filtru = ttk.Combobox(filtru, values=["Toate"] + TIPURI, state="readonly", width=10)
    combo_filtru.set("Toate")
    combo_filtru.pack(side="left", padx=5)
    eticheta_numar = tk.Label(filtru, text="", fg="gray")
    eticheta_numar.pack(side="left", padx=5)
    tk.Label(filtru, text="Click pe o coloană ca să sortezi", fg="gray").pack(side="right")

    # Starea sortării: după ce coloană și în ce sens
    sortare = {"camp": "data_ora", "descrescator": True}

    # Tabelul cu recenzii
    coloane = ("data_ora", "tip", "titlu", "made_by", "rating")
    titluri_coloane = {"data_ora": "Data și ora", "tip": "Tip", "titlu": "Titlu",
                       "made_by": "Realizat de", "rating": "Rating"}
    tabel = ttk.Treeview(frame, columns=coloane, show="headings", height=7)
    for col, latime in [("data_ora", 150), ("tip", 60), ("titlu", 140),
                        ("made_by", 120), ("rating", 60)]:
        # c=col "îngheață" valoarea pentru fiecare coloană (altfel toate ar primi ultima)
        tabel.heading(col, command=lambda c=col: la_click_antet(c))
        tabel.column(col, width=latime, anchor="w")

    scroll = ttk.Scrollbar(frame, orient="vertical", command=tabel.yview)
    tabel.configure(yscrollcommand=scroll.set)
    tabel.grid(row=1, column=0, sticky="nsew")
    scroll.grid(row=1, column=1, sticky="ns")

    # Detalii pentru recenzia selectată: imaginea în stânga, review-ul în dreapta
    detalii = tk.Frame(frame)
    detalii.grid(row=2, column=0, columnspan=2, sticky="we", pady=8)
    eticheta_imagine = tk.Label(detalii, text="", width=22, height=7, relief="groove")
    eticheta_imagine.pack(side="left")
    eticheta_review = tk.Label(detalii, text="Selectează o recenzie ca să vezi detaliile.",
                               anchor="nw", justify="left", wraplength=380)
    eticheta_review.pack(side="left", fill="both", expand=True, padx=10)

    frame.rowconfigure(1, weight=1)
    frame.columnconfigure(0, weight=1)

    recenzii_dupa_id = {}

    def afiseaza_imagine(r):
        cale = cale_absoluta_imagine(r) if r else None
        img = incarca_miniatura(cale) if cale else None
        if img:
            # width/height în pixeli când are poză; în caractere când are text
            eticheta_imagine.config(image=img, text="", width=MARIME_MINIATURA[0],
                                    height=MARIME_MINIATURA[1])
        else:
            text = "fără imagine" if r else ""
            if cale:
                text = "imaginea nu poate\nfi afișată"
            eticheta_imagine.config(image="", text=text, width=22, height=7)
        eticheta_imagine.image = img  # păstrăm referința, altfel Python o șterge

    def recenzie_selectata():
        selectie = tabel.selection()
        return recenzii_dupa_id[int(selectie[0])] if selectie else None

    def actualizeaza_antete():
        """Pune săgeata ▲/▼ pe coloana după care se sortează."""
        for col in coloane:
            text = titluri_coloane[col]
            if col == sortare["camp"]:
                text += " ▼" if sortare["descrescator"] else " ▲"
            tabel.heading(col, text=text)

    def la_click_antet(col):
        # Click pe aceeași coloană = inversează sensul; pe alta = sortează după ea
        if sortare["camp"] == col:
            sortare["descrescator"] = not sortare["descrescator"]
        else:
            sortare["camp"] = col
            # data și ratingul pornesc de la cel mai mare; textul de la A
            sortare["descrescator"] = col in ("data_ora", "rating")
        r = recenzie_selectata()
        reincarca(id_de_selectat=r.id if r else None)

    def reincarca(id_de_selectat=None):
        tabel.delete(*tabel.get_children())
        recenzii_dupa_id.clear()
        tip = combo_filtru.get()
        recenzii = incarca_recenzii(tip=None if tip == "Toate" else tip,
                                    sorteaza_dupa=sortare["camp"],
                                    descrescator=sortare["descrescator"])
        eticheta_numar.config(text=f"{len(recenzii)} recenzii")
        actualizeaza_antete()
        for r in recenzii:
            recenzii_dupa_id[r.id] = r
            # iid = id-ul recenziei, ca să știm ce ștergem
            tabel.insert("", tk.END, iid=str(r.id),
                         values=(r.data_ora or "-", r.tip, r.titlu, r.made_by, f"{r.rating}/5"))
        afiseaza_imagine(None)
        eticheta_review.config(text="Selectează o recenzie ca să vezi detaliile.")
        if id_de_selectat in recenzii_dupa_id:
            tabel.selection_set(str(id_de_selectat))
            tabel.see(str(id_de_selectat))

    def la_selectare(_event):
        r = recenzie_selectata()
        if r:
            eticheta_review.config(text=f"Review: {r.text or '(fără review)'}")
            afiseaza_imagine(r)

    def la_stergere():
        r = recenzie_selectata()
        if not r:
            messagebox.showwarning("Atenție", "Selectează o recenzie din listă.")
            return
        if messagebox.askyesno("Confirmare", f"Ștergi recenzia „{r.titlu}”?"):
            sterge_recenzie(r.id)
            reincarca()

    def la_schimbare_imagine():
        r = recenzie_selectata()
        if not r:
            messagebox.showwarning("Atenție", "Selectează o recenzie din listă.")
            return
        cale = alege_imagine()
        if not cale:
            return
        try:
            seteaza_imagine(r.id, cale)
        except ValueError as e:
            messagebox.showerror("Eroare", str(e))
            return
        reincarca(id_de_selectat=r.id)

    def la_scoatere_imagine():
        r = recenzie_selectata()
        if r and r.cale_imagine and messagebox.askyesno("Confirmare", "Scoți imaginea?"):
            seteaza_imagine(r.id, "")
            reincarca(id_de_selectat=r.id)

    tabel.bind("<<TreeviewSelect>>", la_selectare)
    combo_filtru.bind("<<ComboboxSelected>>", lambda _e: reincarca())

    butoane = tk.Frame(frame)
    butoane.grid(row=3, column=0, columnspan=2)
    tk.Button(butoane, text="Reîmprospătează", command=reincarca).pack(side="left", padx=5)
    tk.Button(butoane, text="Pune / schimbă imaginea", command=la_schimbare_imagine).pack(side="left", padx=5)
    tk.Button(butoane, text="Scoate imaginea", command=la_scoatere_imagine).pack(side="left", padx=5)
    tk.Button(butoane, text="Șterge recenzia", command=la_stergere).pack(side="left", padx=5)

    reincarca()
    return frame, reincarca
