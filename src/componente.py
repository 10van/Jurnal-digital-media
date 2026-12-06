import tkinter as tk
from tkinter import filedialog, font as tkfont
from PIL import Image, ImageTk, ImageOps, ImageDraw, ImageFont, ImageFilter
from tema import Tema


class Forme:
    CALITATE = 3

    @staticmethod
    def rgb(culoare):
        return tuple(int(culoare[i:i + 2], 16) for i in (1, 3, 5))

    @staticmethod
    def gradient(latime, inaltime, culoare1, culoare2):
        c1 = Forme.rgb(culoare1)
        c2 = Forme.rgb(culoare2)
        linie = Image.new("RGB", (256, 1))
        for x in range(256):
            t = x / 255
            linie.putpixel((x, 0), tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)))
        return linie.resize((max(latime, 1), max(inaltime, 1)), Image.BILINEAR)

    @staticmethod
    def masca(latime, inaltime, raza):
        k = Forme.CALITATE
        masca = Image.new("L", (latime * k, inaltime * k), 0)
        ImageDraw.Draw(masca).rounded_rectangle((0, 0, latime * k - 1, inaltime * k - 1),
                                                radius=raza * k, fill=255)
        return masca.resize((latime, inaltime), Image.LANCZOS)

    @staticmethod
    def rotunjit(latime, inaltime, raza, culoare1, culoare2=None, contur=None):
        k = Forme.CALITATE
        mare = Image.new("RGBA", (latime * k, inaltime * k), (0, 0, 0, 0))
        umplere = Forme.gradient(latime * k, inaltime * k, culoare1, culoare2 or culoare1)
        masca = Image.new("L", mare.size, 0)
        ImageDraw.Draw(masca).rounded_rectangle((0, 0, mare.width - 1, mare.height - 1),
                                                radius=raza * k, fill=255)
        mare.paste(umplere, (0, 0), masca)
        if contur:
            ImageDraw.Draw(mare).rounded_rectangle((k // 2, k // 2, mare.width - 1 - k // 2,
                                                    mare.height - 1 - k // 2),
                                                   radius=raza * k, outline=contur, width=k)
        return mare.resize((latime, inaltime), Image.LANCZOS)

    @staticmethod
    def font_pil(marime):
        for cale in [Tema.cale_font(True), "seguisb.ttf", "segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"]:
            try:
                return ImageFont.truetype(cale, marime)
            except Exception:
                pass
        try:
            return ImageFont.load_default(size=marime)
        except Exception:
            return ImageFont.load_default()

    @staticmethod
    def litera(imagine, text, marime, culoare="#ffffff"):
        font = Forme.font_pil(marime)
        desen = ImageDraw.Draw(imagine)
        desen.text((imagine.width / 2, imagine.height / 2), text, fill=culoare, font=font, anchor="mm")
        return imagine


class Imagini:
    @staticmethod
    def patrat(cale, marime, raza=10):
        try:
            imagine = ImageOps.fit(Image.open(cale).convert("RGB"), (marime, marime), Image.LANCZOS)
        except Exception:
            return None
        imagine = imagine.convert("RGBA")
        imagine.putalpha(Forme.masca(marime, marime, Tema.px(raza)))
        return ImageTk.PhotoImage(imagine)

    @staticmethod
    def tip(tip, marime, raza=10):
        culoare1, culoare2 = Tema.CULORI_TIP.get(tip, (Tema.CHENAR, Tema.CARD_DESCHIS))
        imagine = Forme.rotunjit(marime, marime, Tema.px(raza), culoare1, culoare2)
        Forme.litera(imagine, (tip or "?")[:1].upper(), int(marime * 0.42))
        return ImageTk.PhotoImage(imagine)

    @staticmethod
    def gol(marime, raza=10):
        imagine = Forme.rotunjit(marime, marime, Tema.px(raza), Tema.CARD_DESCHIS, contur=Tema.CHENAR)
        Forme.litera(imagine, "+", int(marime * 0.4), Tema.TEXT_SECUNDAR)
        return ImageTk.PhotoImage(imagine)


class Buton(tk.Canvas):
    def __init__(self, parinte, text, comanda, stil="principal", marime=11):
        self.font_buton = Tema.font(marime, True)
        latime = tkfont.Font(font=self.font_buton).measure(text) + Tema.px(40)
        inaltime = Tema.px(44 if marime >= 11 else 36)
        super().__init__(parinte, width=latime, height=inaltime, bg=parinte["bg"],
                         highlightthickness=0, cursor="hand2")
        self.text = text
        self.comanda = comanda
        self.stil = stil
        self.hover = False
        self.imagine = None
        self.bind("<Configure>", lambda e: self.deseneaza())
        self.bind("<Enter>", lambda e: self.seteaza_hover(True))
        self.bind("<Leave>", lambda e: self.seteaza_hover(False))
        self.bind("<Button-1>", lambda e: self.comanda())

    def seteaza_hover(self, valoare):
        self.hover = valoare
        self.deseneaza()

    def schimba_stil(self, stil):
        self.stil = stil
        self.deseneaza()

    def culori(self):
        if self.stil == "principal":
            if self.hover:
                return "#34d399", "#3b82f6", None, "#ffffff"
            return "#10b981", "#2563eb", None, "#ffffff"
        if self.stil == "pericol":
            if self.hover:
                return Tema.PERICOL, "#ef4444", None, "#ffffff"
            return "#2a1416", None, "#5b2327", Tema.PERICOL
        if self.stil in Tema.CULORI_TIP:
            culoare1, culoare2 = Tema.CULORI_TIP[self.stil]
            return culoare1, culoare2, None, "#ffffff"
        contur = Tema.ALBASTRU if self.hover else Tema.CHENAR
        return Tema.CARD_DESCHIS, None, contur, Tema.TEXT

    def deseneaza(self):
        latime = self.winfo_width()
        inaltime = int(self["height"])
        if latime < 4:
            return
        culoare1, culoare2, contur, culoare_text = self.culori()
        self.imagine = ImageTk.PhotoImage(
            Forme.rotunjit(latime, inaltime, Tema.px(10), culoare1, culoare2, contur))
        self.delete("all")
        self.create_image(0, 0, anchor="nw", image=self.imagine)
        self.create_text(latime / 2, inaltime / 2, text=self.text, fill=culoare_text, font=self.font_buton)


class Eticheta(tk.Label):
    def __init__(self, parinte, text):
        super().__init__(parinte, text=text, bg=parinte["bg"], fg=Tema.TEXT_SECUNDAR,
                         font=Tema.font(10, True))


class Camp(tk.Frame):
    def __init__(self, parinte, eticheta, ascuns=False, latime=30):
        super().__init__(parinte, bg=parinte["bg"])
        Eticheta(self, eticheta).pack(anchor="w", pady=(0, Tema.px(6)))
        self.chenar = tk.Frame(self, bg=Tema.FUNDAL, highlightthickness=1,
                               highlightbackground=Tema.CHENAR)
        self.chenar.pack(fill="x")
        self.entry = tk.Entry(self.chenar, bg=Tema.FUNDAL, fg=Tema.TEXT, insertbackground=Tema.TEXT,
                              relief="flat", bd=0, highlightthickness=0, font=Tema.font(12), width=latime,
                              show="•" if ascuns else "")
        self.entry.pack(fill="x", padx=Tema.px(12), pady=Tema.px(10))
        self.entry.bind("<FocusIn>", lambda e: self.chenar.config(highlightbackground=Tema.ALBASTRU))
        self.entry.bind("<FocusOut>", lambda e: self.chenar.config(highlightbackground=Tema.CHENAR))

    def get(self):
        return self.entry.get()

    def goleste(self):
        self.entry.delete(0, tk.END)


class ZonaText(tk.Frame):
    def __init__(self, parinte, eticheta, max_cuvinte, max_caractere):
        super().__init__(parinte, bg=parinte["bg"])
        self.max_cuvinte = max_cuvinte
        self.max_caractere = max_caractere

        Eticheta(self, eticheta).pack(anchor="w", pady=(0, Tema.px(6)))
        jos = tk.Frame(self, bg=self["bg"])
        jos.pack(side="bottom", fill="x", pady=(Tema.px(4), 0))
        self.contor_cuvinte = tk.Label(jos, text="", bg=self["bg"], fg=Tema.TEXT_SECUNDAR, font=Tema.font(9))
        self.contor_cuvinte.pack(side="left")
        self.contor_caractere = tk.Label(jos, text="", bg=self["bg"], fg=Tema.TEXT_SECUNDAR, font=Tema.font(9))
        self.contor_caractere.pack(side="right")

        self.chenar = tk.Frame(self, bg=Tema.FUNDAL, highlightthickness=1,
                               highlightbackground=Tema.CHENAR)
        self.chenar.pack(fill="both", expand=True)
        self.text = tk.Text(self.chenar, height=3, width=30, bg=Tema.FUNDAL, fg=Tema.TEXT,
                            insertbackground=Tema.TEXT, relief="flat", bd=0, highlightthickness=0,
                            font=Tema.font(11), wrap="word")
        self.text.pack(fill="both", expand=True, padx=Tema.px(12), pady=Tema.px(10))
        self.text.bind("<KeyRelease>", self.actualizeaza)
        self.text.bind("<FocusIn>", lambda e: self.chenar.config(highlightbackground=Tema.ALBASTRU))
        self.text.bind("<FocusOut>", lambda e: self.chenar.config(highlightbackground=Tema.CHENAR))
        self.actualizeaza()

    def actualizeaza(self, event=None):
        text = self.get()
        cuvinte = len(text.split())
        caractere = len(text)
        self.contor_cuvinte.config(text=f"{cuvinte} / {self.max_cuvinte} cuvinte",
                                   fg=Tema.PERICOL if cuvinte > self.max_cuvinte else Tema.TEXT_SECUNDAR)
        self.contor_caractere.config(text=f"{caractere} / {self.max_caractere} caractere",
                                     fg=Tema.PERICOL if caractere > self.max_caractere else Tema.TEXT_SECUNDAR)

    def get(self):
        return self.text.get("1.0", tk.END).strip()

    def goleste(self):
        self.text.delete("1.0", tk.END)
        self.actualizeaza()


class SelectorTip(tk.Frame):
    def __init__(self, parinte, optiuni):
        super().__init__(parinte, bg=parinte["bg"])
        self.valoare = ""
        self.butoane = {}
        for optiune in optiuni:
            buton = Buton(self, optiune, lambda v=optiune: self.seteaza(v), stil="secundar", marime=10)
            buton.pack(side="left", padx=(0, Tema.px(8)))
            self.butoane[optiune] = buton

    def seteaza(self, valoare):
        self.valoare = valoare
        for optiune, buton in self.butoane.items():
            buton.schimba_stil(optiune if optiune == valoare else "secundar")

    def get(self):
        return self.valoare

    def goleste(self):
        self.seteaza("")


class SelectorStele(tk.Frame):
    TEXTE = ["", "Slab", "Acceptabil", "Bun", "Foarte bun", "Excelent"]

    def __init__(self, parinte):
        super().__init__(parinte, bg=parinte["bg"])
        self.valoare = 0
        self.stele = []
        for i in range(1, 6):
            stea = tk.Label(self, text="★", font=(Tema.FONT, 18), bg=self["bg"], fg=Tema.CHENAR,
                            cursor="hand2")
            stea.pack(side="left")
            stea.bind("<Button-1>", lambda e, n=i: self.seteaza(n))
            stea.bind("<Enter>", lambda e, n=i: self.coloreaza(n))
            stea.bind("<Leave>", lambda e: self.coloreaza(self.valoare))
            self.stele.append(stea)
        self.eticheta = tk.Label(self, text="", bg=self["bg"], fg=Tema.STEA, font=Tema.font(11, True))
        self.eticheta.pack(side="left", padx=(Tema.px(12), 0))

    def coloreaza(self, n):
        for i, stea in enumerate(self.stele):
            stea.config(fg=Tema.STEA if i < n else Tema.CHENAR)
        self.eticheta.config(text=self.TEXTE[n])

    def seteaza(self, n):
        self.valoare = n
        self.coloreaza(n)

    def get(self):
        return self.valoare

    def goleste(self):
        self.seteaza(0)


class SelectorImagine(tk.Frame):
    def __init__(self, parinte):
        super().__init__(parinte, bg=parinte["bg"])
        self.marime = Tema.px(64)
        self.cale = ""
        self.poza = Imagini.gol(self.marime)

        self.previzualizare = tk.Label(self, image=self.poza, bg=self["bg"], cursor="hand2", bd=0)
        self.previzualizare.pack(side="left")
        self.previzualizare.bind("<Button-1>", lambda e: self.alege())

        dreapta = tk.Frame(self, bg=self["bg"])
        dreapta.pack(side="left", padx=(Tema.px(14), 0))
        self.nume = tk.Label(dreapta, text="Nicio imagine selectată", bg=self["bg"],
                             fg=Tema.TEXT_SECUNDAR, font=Tema.font(10), anchor="w", width=22)
        self.nume.pack(anchor="w", pady=(0, Tema.px(6)))
        butoane = tk.Frame(dreapta, bg=self["bg"])
        butoane.pack(anchor="w")
        Buton(butoane, "Alege imagine", self.alege, stil="secundar", marime=10).pack(side="left")
        Buton(butoane, "Elimină", self.goleste, stil="secundar", marime=10).pack(
            side="left", padx=(Tema.px(8), 0))

    def alege(self):
        cale = filedialog.askopenfilename(
            title="Alege o imagine",
            filetypes=[("Imagini", "*.png *.jpg *.jpeg *.gif *.webp *.bmp"), ("Toate fișierele", "*.*")])
        if not cale:
            return
        poza = Imagini.patrat(cale, self.marime)
        if poza is None:
            self.nume.config(text="Fișierul nu este o imagine", fg=Tema.PERICOL)
            return
        self.cale = cale
        self.poza = poza
        self.previzualizare.config(image=self.poza)
        nume = cale.replace("\\", "/").split("/")[-1]
        if len(nume) > 24:
            nume = nume[:21] + "..."
        self.nume.config(text=nume, fg=Tema.TEXT)

    def get(self):
        return self.cale

    def goleste(self):
        self.cale = ""
        self.poza = Imagini.gol(self.marime)
        self.previzualizare.config(image=self.poza)
        self.nume.config(text="Nicio imagine selectată", fg=Tema.TEXT_SECUNDAR)


class CardStatistica(tk.Canvas):
    def __init__(self, parinte, titlu, culoare1, culoare2):
        super().__init__(parinte, height=Tema.px(96), bg=parinte["bg"], highlightthickness=0)
        self.titlu = titlu
        self.valoare = "-"
        self.culoare1 = culoare1
        self.culoare2 = culoare2
        self.imagine = None
        self.bind("<Configure>", lambda e: self.deseneaza())

    def seteaza(self, valoare):
        self.valoare = valoare
        self.deseneaza()

    def deseneaza(self):
        latime = self.winfo_width()
        inaltime = int(self["height"])
        if latime < 4:
            return
        self.imagine = ImageTk.PhotoImage(
            Forme.rotunjit(latime, inaltime, Tema.px(14), self.culoare1, self.culoare2))
        self.delete("all")
        self.create_image(0, 0, anchor="nw", image=self.imagine)
        self.create_text(Tema.px(20), Tema.px(20), anchor="nw", text=self.titlu.upper(),
                         fill="#dbe7f3", font=Tema.font(9, True))
        self.create_text(Tema.px(20), inaltime - Tema.px(16), anchor="sw", text=self.valoare,
                         fill="#ffffff", font=Tema.font(24, True))


class Logo(tk.Label):
    def __init__(self, parinte, marime=36):
        marime = Tema.px(marime)
        imagine = Forme.rotunjit(marime, marime, Tema.px(10), Tema.VERDE, Tema.ALBASTRU)
        Forme.litera(imagine, "J", int(marime * 0.5))
        self.imagine = ImageTk.PhotoImage(imagine)
        super().__init__(parinte, image=self.imagine, bg=parinte["bg"], bd=0)


class Avatar(tk.Label):
    def __init__(self, parinte, nume, marime=36):
        marime = Tema.px(marime)
        imagine = Forme.rotunjit(marime, marime, marime // 2, Tema.CYAN, Tema.ALBASTRU)
        Forme.litera(imagine, nume[:1].upper(), int(marime * 0.45))
        self.imagine = ImageTk.PhotoImage(imagine)
        super().__init__(parinte, image=self.imagine, bg=parinte["bg"], bd=0)


class Notificare(tk.Canvas):
    curenta = None

    def __init__(self, fereastra, mesaj, culoare1="#10b981", culoare2="#2563eb"):
        if Notificare.curenta is not None and Notificare.curenta.winfo_exists():
            Notificare.curenta.destroy()
        font_mesaj = Tema.font(11, True)
        latime = tkfont.Font(font=font_mesaj).measure(mesaj) + Tema.px(48)
        inaltime = Tema.px(44)
        super().__init__(fereastra, width=latime, height=inaltime, bg=Tema.FUNDAL, highlightthickness=0)
        self.imagine = ImageTk.PhotoImage(
            Forme.rotunjit(latime, inaltime, inaltime // 2, culoare1, culoare2))
        self.create_image(0, 0, anchor="nw", image=self.imagine)
        self.create_text(latime / 2, inaltime / 2, text=mesaj, fill="#ffffff", font=font_mesaj)
        self.place(relx=0.5, y=Tema.px(20), anchor="n")
        tk.Misc.lift(self)
        Notificare.curenta = self
        self.after(2500, self.destroy)


class PanouLogin(tk.Canvas):
    def __init__(self, parinte):
        super().__init__(parinte, bg=Tema.FUNDAL, highlightthickness=0)
        self.imagini = []
        self.bind("<Configure>", self.deseneaza)

    def fundal(self, latime, inaltime):
        mic = Image.new("RGB", (max(latime // 6, 1), max(inaltime // 6, 1)), Tema.FUNDAL)
        desen = ImageDraw.Draw(mic)
        w, h = mic.size
        desen.ellipse((-w * 0.2, -h * 0.15, w * 0.6, h * 0.45), fill="#0b5e45")
        desen.ellipse((w * 0.45, h * 0.05, w * 1.25, h * 0.6), fill="#1e40af")
        desen.ellipse((w * 0.1, h * 0.55, w * 0.85, h * 1.2), fill="#0e5a6b")
        mic = mic.filter(ImageFilter.GaussianBlur(min(w, h) * 0.16))
        return ImageTk.PhotoImage(mic.resize((latime, inaltime), Image.BICUBIC))

    def pastila(self, x, y, tip):
        font_pastila = Tema.font(10, True)
        latime = tkfont.Font(font=font_pastila).measure(tip) + Tema.px(32)
        inaltime = Tema.px(34)
        culoare1, culoare2 = Tema.CULORI_TIP[tip]
        imagine = ImageTk.PhotoImage(Forme.rotunjit(latime, inaltime, inaltime // 2, culoare1, culoare2))
        self.imagini.append(imagine)
        self.create_image(x, y, anchor="nw", image=imagine)
        self.create_text(x + latime / 2, y + inaltime / 2, text=tip, fill="#ffffff", font=font_pastila)
        return latime

    def deseneaza(self, event):
        self.delete("all")
        latime, inaltime = event.width, event.height
        if latime < 10 or inaltime < 10:
            return
        margine = Tema.px(64)
        self.imagini = [self.fundal(latime, inaltime)]
        self.create_image(0, 0, anchor="nw", image=self.imagini[0])

        logo = Forme.rotunjit(Tema.px(36), Tema.px(36), Tema.px(10), Tema.VERDE, Tema.ALBASTRU)
        Forme.litera(logo, "J", Tema.px(18))
        self.imagini.append(ImageTk.PhotoImage(logo))
        self.create_image(margine, margine, anchor="nw", image=self.imagini[-1])
        self.create_text(margine + Tema.px(50), margine + Tema.px(18), anchor="w", fill=Tema.TEXT,
                         text="Jurnal Digital Media", font=Tema.font(13, True))

        mijloc = inaltime / 2
        self.create_text(margine, mijloc - Tema.px(30), anchor="sw", fill="#ffffff",
                         font=Tema.font(36, True), text="review it!")
        self.create_text(margine, mijloc - Tema.px(26), anchor="nw", fill=Tema.VERDE,
                         font=Tema.font(36, True), text="movies, games & more.")
        self.create_text(margine, mijloc + Tema.px(50), anchor="nw", fill="#b8c7d4",
                         font=Tema.font(13), width=latime - 2 * margine,
                         text="Ține evidența filmelor, serialelor, cărților și jocurilor tale. "
                              "Notează-le, adaugă o imagine și regăsește-le oricând.")

        x = margine
        for tip in Tema.CULORI_TIP:
            x += self.pastila(x, mijloc + Tema.px(130), tip) + Tema.px(10)


