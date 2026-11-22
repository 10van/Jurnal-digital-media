import json
import re
import sys
import os

import pytest

# Ca "from models import ..." din storage.py să meargă și când rulăm pytest din rădăcină
sys.path.insert(0, os.path.dirname(__file__))

import storage
from models import valideaza, Recenzie


@pytest.fixture
def fisier_temp(tmp_path, monkeypatch):
    """Fiecare test lucrează pe un JSON temporar, nu pe data/recenzii.json real."""
    cale = tmp_path / "recenzii.json"
    monkeypatch.setattr(storage, "CALE_FISIER", str(cale))
    return cale


def test_titlu_gol_respins():
    assert valideaza("Film", "  ", 4) != []


def test_date_valide_acceptate():
    assert valideaza("Film", "Dune", 5, made_by="Villeneuve", text="foarte bun") == []


def test_salvare_pune_id_si_data_ora(fisier_temp):
    r = storage.salveaza_recenzie(Recenzie("Film", "Dune", 5, made_by="Villeneuve"))
    assert r.id == 1
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}", r.data_ora)


def test_incarca_recenzii(fisier_temp):
    storage.salveaza_recenzie(Recenzie("Film", "A", 3, made_by="x"))
    storage.salveaza_recenzie(Recenzie("Carte", "B", 4, made_by="y"))
    recenzii = storage.incarca_recenzii()
    assert [r.titlu for r in recenzii] == ["B", "A"]  # cele mai noi primele


def test_stergere(fisier_temp):
    a = storage.salveaza_recenzie(Recenzie("Film", "A", 3, made_by="x"))
    b = storage.salveaza_recenzie(Recenzie("Joc", "B", 2, made_by="y"))
    assert storage.sterge_recenzie(a.id) is True
    assert storage.sterge_recenzie(a.id) is False  # deja ștearsă
    assert [r.id for r in storage.incarca_recenzii()] == [b.id]


def test_id_nu_se_refoloseste_dupa_stergere(fisier_temp):
    storage.salveaza_recenzie(Recenzie("Film", "A", 3, made_by="x"))
    b = storage.salveaza_recenzie(Recenzie("Film", "B", 3, made_by="x"))
    storage.sterge_recenzie(1)
    c = storage.salveaza_recenzie(Recenzie("Film", "C", 3, made_by="x"))
    assert c.id == b.id + 1


def test_migrare_recenzii_vechi_fara_id(fisier_temp):
    vechi = [{"tip": "Film", "titlu": "k", "rating": 1, "made_by": "sda",
              "text": "asd", "cale_imagine": ""}]
    fisier_temp.write_text(json.dumps(vechi), encoding="utf-8")
    recenzii = storage.incarca_recenzii()
    assert recenzii[0].id == 1
    assert recenzii[0].data_ora == ""
    assert json.loads(fisier_temp.read_text(encoding="utf-8"))[0]["id"] == 1
