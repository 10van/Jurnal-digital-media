import tkinter as tk
from api import Api
from tema import Tema
from gui import FereastraLogin, EcranPrincipal


class Aplicatie(tk.Tk):
    def __init__(self):
        Tema.activeaza_claritate()
        super().__init__()
        self.title("Jurnal Digital Media")
        self.geometry("1440x900")
        self.minsize(1200, 760)
        try:
            self.state("zoomed")
        except tk.TclError:
            pass
        Tema.aplica(self)
        self.api = Api()
        self.ecran = None
        self.arata_login()

    def schimba_ecran(self, ecran_nou):
        if self.ecran is not None:
            self.ecran.destroy()
        self.ecran = ecran_nou
        self.ecran.pack(fill="both", expand=True)

    def arata_login(self):
        self.schimba_ecran(FereastraLogin(self, self.api, self.arata_formular))

    def arata_formular(self, username):
        self.schimba_ecran(EcranPrincipal(self, self.api, username, self.arata_login))


if __name__ == "__main__":
    Aplicatie().mainloop()
