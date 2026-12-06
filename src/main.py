import tkinter as tk
from api import Api
from gui import FereastraLogin, FormularRecenzie


class Aplicatie(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Jurnal Digital Media")
        self.geometry("1920x1080")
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
        self.schimba_ecran(FormularRecenzie(self, self.api, username, self.arata_login))


if __name__ == "__main__":
    Aplicatie().mainloop()
