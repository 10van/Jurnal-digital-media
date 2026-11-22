import os
from dataclasses import dataclass

TIPURI = ["Film", "Serial", "Carte", "Joc"]
MAX_CUVINTE = 100
EXTENSII_IMAGINE = (".png", ".jpg", ".jpeg", ".gif")


@dataclass
class Recenzie:
    tip: str
    titlu: str
    rating: int
    made_by: str = ""
    text: str = ""
    cale_imagine: str = ""
    # Câmpuri completate AUTOMAT de storage.py la salvare (nu le setează GUI-ul)
    id: int = 0
    data_ora: str = ""


def valideaza_imagine(cale):
    """Întoarce un mesaj de eroare sau None dacă imaginea e ok (sau lipsește)."""
    if not cale:
        return None
    if not os.path.isfile(cale):
        return "Fișierul imagine nu există."
    if not cale.lower().endswith(EXTENSII_IMAGINE):
        return "Imaginea trebuie să fie PNG, JPG sau GIF."
    return None


def valideaza(tip, titlu, rating, made_by="", text="", cale_imagine=""):
    """Întoarce o listă de erori. Lista goală înseamnă că datele sunt valide"""
    erori = []
    if tip not in TIPURI:
        erori.append("Selectați tipul media.")
    if not titlu.strip():
        erori.append("Titlul nu poate fi gol.")
    if not made_by.strip():
        erori.append("Adăugați creatorul.")
    if not isinstance(rating, int) or not 1 <= rating <= 5:
        erori.append("Ratingul trebuie să fie între 1 și 5.")
    n = len(text.split())
    if n > MAX_CUVINTE:
        erori.append(f"Review-ul are {n} cuvinte (maxim {MAX_CUVINTE}).")
    eroare_imagine = valideaza_imagine(cale_imagine)
    if eroare_imagine:
        erori.append(eroare_imagine)
    return erori
