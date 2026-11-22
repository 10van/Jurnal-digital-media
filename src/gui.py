import tkinter as tk
from tkinter import ttk, messagebox
from models import TIPURI, valideaza, Recenzie
from storage import salveaza_recenzie, incarca_recenzii, sterge_recenzie


def creare_formular(parinte, la_salvat=None):
    """la_salvat = funcție apelată după o salvare reușită (ex: reîncarcă lista)."""
    frame = tk.Frame(parinte, padx=20, pady=20)

    # Rând 0 - Tip
    tk.Label(frame, text="Tip Media:").grid(row=0, column=0, sticky="w")
    combo_tip = ttk.Combobox(frame, values=TIPURI, state="readonly")
    combo_tip.grid(row=0, column=1, pady=5)
    combo_tip.set("Selectați tipul")

    # Rând 1 - Titlu
    tk.Label(frame, text="Titlu:").grid(row=1, column=0, sticky="w")
    entry_titlu = tk.Entry(frame, width=30)
    entry_titlu.grid(row=1, column=1, pady=5)

    # Rând 2 - Realizat de
    tk.Label(frame, text="Realizat de:").grid(row=2, column=0, sticky="w")
    entry_made_by = tk.Entry(frame, width=30)
    entry_made_by.grid(row=2, column=1, pady=5)

    # Rând 3 - Rating
    tk.Label(frame, text="Rating (1-5):").grid(row=3, column=0, sticky="w")
    spin_rating = tk.Spinbox(frame, from_=1, to=5, width=5)
    spin_rating.grid(row=3, column=1, sticky="w", pady=5)

    # Rând 4 - Review
    tk.Label(frame, text="Review (opțional):").grid(row=4, column=0, sticky="nw")
    text_review = tk.Text(frame, width=30, height=5)
    text_review.grid(row=4, column=1, pady=5)

    def goleste_formular():
        combo_tip.set("Selectați tipul")
        entry_titlu.delete(0, tk.END)
        entry_made_by.delete(0, tk.END)
        spin_rating.delete(0, tk.END)
        spin_rating.insert(0, "1")
        text_review.delete("1.0", tk.END)

    def la_salvare():
        tip = combo_tip.get()
        titlu = entry_titlu.get()
        made_by = entry_made_by.get()
        try:
            rating = int(spin_rating.get())
        except ValueError:
            rating = 0
        review = text_review.get("1.0", tk.END).strip()

        erori = valideaza(tip, titlu, rating, made_by, review)

        if erori:
            messagebox.showerror("Eroare", "\n".join(erori))
        else:
            recenzie_noua = Recenzie(tip, titlu, rating, made_by=made_by, text=review)
            salveaza_recenzie(recenzie_noua)
            messagebox.showinfo("Succes", "Recenzia a fost salvată cu succes!")
            goleste_formular()
            if la_salvat:
                la_salvat()

    # Rând 5 - Buton
    tk.Button(frame, text="Salvează Recenzia", command=la_salvare).grid(
        row=5, column=0, columnspan=2, pady=15)
    return frame


def creare_lista(parinte):
    """Tab-ul cu recenziile salvate. Întoarce (frame, functia_de_reincarcare)."""
    frame = tk.Frame(parinte, padx=10, pady=10)

    # Tabelul cu recenzii
    coloane = ("data_ora", "tip", "titlu", "made_by", "rating")
    tabel = ttk.Treeview(frame, columns=coloane, show="headings", height=8)
    for col, titlu_col, latime in [
        ("data_ora", "Data și ora", 150),
        ("tip", "Tip", 60),
        ("titlu", "Titlu", 140),
        ("made_by", "Realizat de", 120),
        ("rating", "Rating", 60),
    ]:
        tabel.heading(col, text=titlu_col)
        tabel.column(col, width=latime, anchor="w")

    scroll = ttk.Scrollbar(frame, orient="vertical", command=tabel.yview)
    tabel.configure(yscrollcommand=scroll.set)
    tabel.grid(row=0, column=0, sticky="nsew")
    scroll.grid(row=0, column=1, sticky="ns")

    # Textul review-ului pentru recenzia selectată
    eticheta_review = tk.Label(frame, text="Selectează o recenzie ca să vezi review-ul.",
                               anchor="nw", justify="left", wraplength=540)
    eticheta_review.grid(row=1, column=0, columnspan=2, sticky="we", pady=8)

    frame.rowconfigure(0, weight=1)
    frame.columnconfigure(0, weight=1)

    recenzii_dupa_id = {}

    def reincarca():
        tabel.delete(*tabel.get_children())
        recenzii_dupa_id.clear()
        for r in incarca_recenzii():
            recenzii_dupa_id[r.id] = r
            # iid = id-ul recenziei, ca să știm ce ștergem
            tabel.insert("", tk.END, iid=str(r.id),
                         values=(r.data_ora or "-", r.tip, r.titlu, r.made_by, f"{r.rating}/5"))
        eticheta_review.config(text="Selectează o recenzie ca să vezi review-ul.")

    def la_selectare(_event):
        selectie = tabel.selection()
        if selectie:
            r = recenzii_dupa_id[int(selectie[0])]
            eticheta_review.config(text=f"Review: {r.text or '(fără review)'}")

    def la_stergere():
        selectie = tabel.selection()
        if not selectie:
            messagebox.showwarning("Atenție", "Selectează o recenzie din listă.")
            return
        r = recenzii_dupa_id[int(selectie[0])]
        if messagebox.askyesno("Confirmare", f"Ștergi recenzia „{r.titlu}”?"):
            sterge_recenzie(r.id)
            reincarca()

    tabel.bind("<<TreeviewSelect>>", la_selectare)

    butoane = tk.Frame(frame)
    butoane.grid(row=2, column=0, columnspan=2)
    tk.Button(butoane, text="Reîmprospătează", command=reincarca).pack(side="left", padx=5)
    tk.Button(butoane, text="Șterge selectată", command=la_stergere).pack(side="left", padx=5)

    reincarca()
    return frame, reincarca
