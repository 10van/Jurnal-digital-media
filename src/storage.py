import json
import os
from dataclasses import asdict, fields
from datetime import datetime

from models import Recenzie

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


def _din_dict(d):
    """Transformă un dicționar din JSON într-un obiect Recenzie.
    Ignoră cheile necunoscute ca să nu crape la fișiere mai vechi/noi."""
    campuri = {c.name for c in fields(Recenzie)}
    return Recenzie(**{k: v for k, v in d.items() if k in campuri})


# ---------- Funcțiile publice (pe astea le folosește GUI-ul) ----------

def salveaza_recenzie(recenzie_noua):
    """Adaugă o recenzie nouă. Pune automat id-ul și data/ora salvării."""
    data = _citeste_tot()
    recenzie_noua.id = max((d["id"] for d in data), default=0) + 1
    recenzie_noua.data_ora = _acum()
    data.append(asdict(recenzie_noua))
    _scrie_tot(data)
    return recenzie_noua


def incarca_recenzii():
    """Întoarce toate recenziile ca listă de obiecte Recenzie, cele mai noi primele."""
    recenzii = [_din_dict(d) for d in _citeste_tot()]
    return sorted(recenzii, key=lambda r: r.id, reverse=True)


def gaseste_recenzie(id_recenzie):
    """Întoarce recenzia cu id-ul dat sau None dacă nu există."""
    for d in _citeste_tot():
        if d["id"] == id_recenzie:
            return _din_dict(d)
    return None


def sterge_recenzie(id_recenzie):
    """Șterge recenzia cu id-ul dat. Întoarce True dacă a șters ceva, False altfel."""
    data = _citeste_tot()
    ramase = [d for d in data if d["id"] != id_recenzie]
    if len(ramase) == len(data):
        return False
    _scrie_tot(ramase)
    return True
