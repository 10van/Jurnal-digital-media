import tkinter as tk
from tkinter import ttk
from gui import creare_formular, creare_lista


def main():
    root = tk.Tk()
    root.title("Jurnal Digital Media")
    root.geometry("620x420")

    # Două tab-uri: unul pentru adăugare, unul pentru lista de recenzii
    taburi = ttk.Notebook(root)
    taburi.pack(fill="both", expand=True)

    lista, reincarca_lista = creare_lista(taburi)
    # După fiecare salvare, lista se actualizează singură
    formular = creare_formular(taburi, la_salvat=reincarca_lista)

    taburi.add(formular, text="Adaugă recenzie")
    taburi.add(lista, text="Recenziile mele")

    # Menține fereastra deschisă
    root.mainloop()


if __name__ == "__main__":
    main()
