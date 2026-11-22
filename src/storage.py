import json
import os
import shutil
from dataclasses import asdict, fields
from datetime import datetime

from models import Recenzie, TIPURI, valideaza_imagine

# Calea către fișierul JSON raportată la directorul rădăcină al proiectului
CALE_FISIER = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "recenzii.json"))

FORMAT_DATA_ORA = "%Y-%m-%d %H:%M:%S"


# ---------- Funcții interne (încep cu _ , nu sunt folosite din afară) ----------

def _acum():
    """Data și ora curentă ca text, ex: '2026-11-22 16:57:03'."""
    return datetime.now().strftime(FORMAT_DATA_ORA)


def _citeste_tot():
    """Citește fișierul JSON și întoarce lista de dicționare.
    Recenziile vechi, salvate înainte să existe 'id', primesc un id acum."""
    if not os.path.exists(CALE_FISIER):
        return []
    with open(CALE_FISIER, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            return []

    # Migrare: dăm id-uri recenziilor care nu au și salvăm, ca să rămână fixe
    urmatorul_id = max((d.get("id", 0) for d in data), default=0) + 1
    modificat = False
    for d in data:
        if not d.get("id"):
            d["id"] = urmatorul_id
            urmatorul_id += 1
            modificat = True
        d.setdefault("data_ora", "")
    if modificat:
        _scrie_tot(data)
    return data


def _scrie_tot(data):
    """Suprascrie fișierul JSON cu lista primită."""
    os.makedirs(os.path.dirname(CALE_FISIER), exist_ok=True)
    with open(CALE_FISIER, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


def _dir_date():
    """Folderul 'data' (cel în care stă recenzii.json)."""
    return os.path.dirname(CALE_FISIER)


def _copiaza_imagine(cale_sursa, id_recenzie):
    """Copiază imaginea în data/imagini/<id>.<ext> și întoarce calea RELATIVĂ
    față de folderul data (ex: 'imagini/3.png'), ca proiectul să meargă și mutat."""
    eroare = valideaza_imagine(cale_sursa)
    if eroare:
        raise ValueError(eroare)
    extensie = os.path.splitext(cale_sursa)[1].lower()
    nume_relativ = os.path.join("imagini", f"{id_recenzie}{extensie}")
    destinatie = os.path.join(_dir_date(), nume_relativ)
    os.makedirs(os.path.dirname(destinatie), exist_ok=True)
    shutil.copy2(cale_sursa, destinatie)
    return nume_relativ.replace(os.sep, "/")


def _sterge_fisier_imagine(cale_relativa):
    """Șterge imaginea copiată, dacă există."""
    if cale_relativa:
        cale = os.path.join(_dir_date(), cale_relativa)
        if os.path.isfile(cale):
            os.remove(cale)


def _din_dict(d):
    """Transformă un dicționar din JSON într-un obiect Recenzie.
    Ignoră cheile necunoscute ca să nu crape la fișiere mai vechi/noi."""
    campuri = {c.name for c in fields(Recenzie)}
    return Recenzie(**{k: v for k, v in d.items() if k in campuri})


# ---------- Funcțiile publice (pe astea le folosește GUI-ul) ----------

def salveaza_recenzie(recenzie_noua):
    """Adaugă o recenzie nouă. Pune automat id-ul și data/ora salvării.
    Dacă recenzie_noua.cale_imagine e o cale de pe calculator, copiază imaginea
    în data/imagini/ și salvează în JSON calea copiei."""
    data = _citeste_tot()
    recenzie_noua.id = max((d["id"] for d in data), default=0) + 1
    recenzie_noua.data_ora = _acum()
    if recenzie_noua.cale_imagine:
        recenzie_noua.cale_imagine = _copiaza_imagine(recenzie_noua.cale_imagine, recenzie_noua.id)
    data.append(asdict(recenzie_noua))
    _scrie_tot(data)
    return recenzie_noua


CAMPURI_SORTARE = ("data_ora", "tip", "titlu", "made_by", "rating")


def _cheie_sortare(camp):
    """Întoarce funcția după care se compară recenziile la sortare."""
    if camp == "data_ora":
        # id-ul crește odată cu timpul și merge și pentru recenziile vechi fără dată
        return lambda r: r.id
    if camp == "tip":
        # ordinea din TIPURI (Film, Serial, Carte, Joc); tipurile necunoscute la final
        return lambda r: TIPURI.index(r.tip) if r.tip in TIPURI else len(TIPURI)
    if camp == "rating":
        return lambda r: r.rating
    return lambda r: getattr(r, camp).lower()  # titlu, made_by: fără diferență A/a


def incarca_recenzii(tip=None, sorteaza_dupa="data_ora", descrescator=True):
    """Întoarce recenziile ca listă de obiecte Recenzie.
    tip           = "Film", "Joc"... ca să le primești doar pe acelea (None = toate)
    sorteaza_dupa = unul din CAMPURI_SORTARE
    descrescator  = True: cele mai noi / cel mai mare rating / Z→A primele
    Implicit: toate, cele mai noi primele."""
    if sorteaza_dupa not in CAMPURI_SORTARE:
        raise ValueError(f"Nu se poate sorta după '{sorteaza_dupa}'.")
    recenzii = [_din_dict(d) for d in _citeste_tot()]
    if tip:
        recenzii = [r for r in recenzii if r.tip == tip]
    # Întâi după id (cele mai noi primele), apoi după câmpul ales. Sortarea în Python
    # e "stabilă": la egalitate (ex: două filme) rămâne ordinea de la primul pas.
    recenzii.sort(key=lambda r: r.id, reverse=True)
    recenzii.sort(key=_cheie_sortare(sorteaza_dupa), reverse=descrescator)
    return recenzii


def gaseste_recenzie(id_recenzie):
    """Întoarce recenzia cu id-ul dat sau None dacă nu există."""
    for d in _citeste_tot():
        if d["id"] == id_recenzie:
            return _din_dict(d)
    return None


def sterge_recenzie(id_recenzie):
    """Șterge recenzia cu id-ul dat (și imaginea ei). Întoarce True dacă a șters ceva."""
    data = _citeste_tot()
    ramase = [d for d in data if d["id"] != id_recenzie]
    if len(ramase) == len(data):
        return False
    for d in data:
        if d["id"] == id_recenzie:
            _sterge_fisier_imagine(d.get("cale_imagine", ""))
    _scrie_tot(ramase)
    return True


def seteaza_imagine(id_recenzie, cale_sursa):
    """Pune sau schimbă imaginea unei recenzii existente.
    cale_sursa = "" scoate imaginea. Întoarce True dacă recenzia există."""
    data = _citeste_tot()
    for d in data:
        if d["id"] == id_recenzie:
            noua = _copiaza_imagine(cale_sursa, id_recenzie) if cale_sursa else ""
            veche = d.get("cale_imagine", "")
            if veche and veche != noua:  # ex: era .png, acum e .jpg
                _sterge_fisier_imagine(veche)
            d["cale_imagine"] = noua
            _scrie_tot(data)
            return True
    return False


def cale_absoluta_imagine(recenzie):
    """Calea completă către imaginea recenziei, sau None dacă nu are / lipsește."""
    if not recenzie.cale_imagine:
        return None
    cale = os.path.join(_dir_date(), recenzie.cale_imagine)
    return cale if os.path.isfile(cale) else None
