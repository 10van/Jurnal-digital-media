from dataclasses import dataclass

TIPURI = ["Film", "Serial", "Carte", "Joc"]
MAX_CUVINTE = 100
MAX_CARACTERE = 1000


@dataclass
class Recenzie:
    tip: str
    titlu: str
    rating: int
    made_by: str = ""
    text: str = ""
    cale_imagine: str = ""
    data_salvare: str = ""


class Validator:
    @staticmethod
    def valideaza_recenzie(tip, titlu, rating, made_by="", text=""):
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
        if len(text) > MAX_CARACTERE:
            erori.append(f"Review-ul are {len(text)} caractere (maxim {MAX_CARACTERE}).")
        return erori

    @staticmethod
    def valideaza_cont(username, parola):
        erori = []
        if not username.isalnum():
            erori.append("Username-ul poate conține doar litere și cifre.")
        if len(parola) < 4:
            erori.append("Parola trebuie să aibă minim 4 caractere.")
        return erori
