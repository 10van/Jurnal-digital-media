import os
import sys
import ctypes
from tkinter import ttk, font as tkfont


class Tema:
    FUNDAL = "#06090c"
    CARD = "#0d1217"
    CARD_DESCHIS = "#131a21"
    CHENAR = "#1f2933"
    TEXT = "#eef3f7"
    TEXT_SECUNDAR = "#8a99a6"
    VERDE = "#34d399"
    ALBASTRU = "#3b82f6"
    ALBASTRU_DESCHIS = "#60a5fa"
    CYAN = "#22d3ee"
    STEA = "#fbbf24"
    PERICOL = "#f87171"
    SELECTIE = "#1d3557"
    CULORI_TIP = {
        "Film": ("#34d399", "#059669"),
        "Serial": ("#60a5fa", "#2563eb"),
        "Carte": ("#22d3ee", "#0891b2"),
        "Joc": ("#a5b4fc", "#6366f1"),
    }
    FONT = "Segoe UI"
    SCARA = 1.0
    FOLDER_FONTURI = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "fonts"))
    FONTURI = ["Inter-Regular.ttf", "Inter-SemiBold.ttf", "Inter-Bold.ttf"]

    @staticmethod
    def activeaza_claritate():
        if sys.platform.startswith("win"):
            try:
                ctypes.windll.shcore.SetProcessDpiAwareness(1)
            except Exception:
                pass

    @staticmethod
    def alege_font(root):
        if sys.platform == "darwin":
            Tema.FONT = tkfont.nametofont("TkDefaultFont").actual("family")
            return
        if sys.platform.startswith("win"):
            incarcate = 0
            for nume in Tema.FONTURI:
                cale = os.path.join(Tema.FOLDER_FONTURI, nume)
                if os.path.exists(cale):
                    incarcate += ctypes.windll.gdi32.AddFontResourceExW(cale, 0x10, 0)
            if incarcate > 0:
                Tema.FONT = "Inter"
                return
        if "Inter" in tkfont.families(root):
            Tema.FONT = "Inter"

    @staticmethod
    def cale_font(gros=True):
        return os.path.join(Tema.FOLDER_FONTURI, Tema.FONTURI[1] if gros else Tema.FONTURI[0])

    @staticmethod
    def px(valoare):
        return int(valoare * Tema.SCARA)

    @staticmethod
    def font(marime=11, gros=False):
        return (Tema.FONT, marime, "bold" if gros else "normal")

    @staticmethod
    def aplica(root):
        Tema.alege_font(root)
        Tema.SCARA = max(1.0, root.winfo_fpixels("1i") / 96)
        root.configure(bg=Tema.FUNDAL)

        stil = ttk.Style(root)
        stil.theme_use("clam")
        stil.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
        stil.configure("Treeview", background=Tema.CARD, fieldbackground=Tema.CARD,
                       foreground=Tema.TEXT, rowheight=Tema.px(60), borderwidth=0, indent=0,
                       font=Tema.font(10))
        stil.map("Treeview", background=[("selected", Tema.SELECTIE)],
                 foreground=[("selected", "#ffffff")])
        stil.configure("Treeview.Heading", background=Tema.CARD, foreground=Tema.TEXT_SECUNDAR,
                       relief="flat", borderwidth=0, font=Tema.font(9, True),
                       padding=(Tema.px(10), Tema.px(10)))
        stil.map("Treeview.Heading", background=[("active", Tema.CARD_DESCHIS)],
                 foreground=[("active", Tema.TEXT)])
        stil.layout("Vertical.TScrollbar", [("Vertical.Scrollbar.trough", {"sticky": "ns", "children": [
            ("Vertical.Scrollbar.thumb", {"expand": "1", "sticky": "nswe"})]})])
        stil.configure("Vertical.TScrollbar", background=Tema.CHENAR, troughcolor=Tema.CARD,
                       bordercolor=Tema.CARD, lightcolor=Tema.CHENAR, darkcolor=Tema.CHENAR,
                       gripcount=0, relief="flat", width=Tema.px(8))
        stil.map("Vertical.TScrollbar", background=[("active", Tema.ALBASTRU)])
