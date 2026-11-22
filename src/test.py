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


# ---------- Imagini ----------

@pytest.fixture
def poza(tmp_path):
    """O 'imagine' falsă de test (pentru backend contează doar fișierul)."""
    cale = tmp_path / "poza_mea.png"
    cale.write_bytes(b"\x89PNG fake")
    return cale


def test_imagine_copiata_la_salvare(fisier_temp, poza):
    r = storage.salveaza_recenzie(Recenzie("Film", "A", 3, made_by="x", cale_imagine=str(poza)))
    assert r.cale_imagine == "imagini/1.png"
    assert storage.cale_absoluta_imagine(r) is not None
    poza.unlink()  # originalul dispare, copia rămâne
    assert storage.cale_absoluta_imagine(storage.gaseste_recenzie(1)) is not None


def test_stergere_sterge_si_imaginea(fisier_temp, poza):
    r = storage.salveaza_recenzie(Recenzie("Film", "A", 3, made_by="x", cale_imagine=str(poza)))
    cale = storage.cale_absoluta_imagine(r)
    storage.sterge_recenzie(r.id)
    assert not os.path.exists(cale)


def test_seteaza_imagine_pe_recenzie_existenta(fisier_temp, poza, tmp_path):
    r = storage.salveaza_recenzie(Recenzie("Film", "A", 3, made_by="x"))
    assert storage.seteaza_imagine(r.id, str(poza)) is True
    assert storage.gaseste_recenzie(r.id).cale_imagine == "imagini/1.png"
    jpg = tmp_path / "alta.jpg"
    jpg.write_bytes(b"jpg")
    storage.seteaza_imagine(r.id, str(jpg))  # schimbare .png -> .jpg
    assert storage.gaseste_recenzie(r.id).cale_imagine == "imagini/1.jpg"
    assert not (tmp_path / "imagini" / "1.png").exists()
    storage.seteaza_imagine(r.id, "")  # scoatere imagine
    assert storage.gaseste_recenzie(r.id).cale_imagine == ""
    assert storage.seteaza_imagine(999, str(poza)) is False


def test_validare_imagine(poza, tmp_path):
    assert valideaza("Film", "A", 3, made_by="x", cale_imagine=str(poza)) == []
    assert valideaza("Film", "A", 3, made_by="x", cale_imagine="nu_exista.png") != []
    txt = tmp_path / "doc.txt"
    txt.write_text("x")
    assert valideaza("Film", "A", 3, made_by="x", cale_imagine=str(txt)) != []


# ---------- Filtrare și sortare ----------

@pytest.fixture
def cateva_recenzii(fisier_temp):
    for tip, titlu, rating in [("Joc", "zelda", 5), ("Film", "Alien", 4),
                               ("Carte", "Dune", 2), ("Film", "Batman", 3)]:
        storage.salveaza_recenzie(Recenzie(tip, titlu, rating, made_by="x"))


def test_filtrare_dupa_tip(cateva_recenzii):
    filme = storage.incarca_recenzii(tip="Film")
    assert [r.titlu for r in filme] == ["Batman", "Alien"]  # cele mai noi primele
    assert storage.incarca_recenzii(tip="Serial") == []


def test_sortare_dupa_tip(cateva_recenzii):
    recenzii = storage.incarca_recenzii(sorteaza_dupa="tip", descrescator=False)
    # ordinea din TIPURI: Film, Serial, Carte, Joc; la egalitate, cele mai noi primele
    assert [r.titlu for r in recenzii] == ["Batman", "Alien", "Dune", "zelda"]


def test_sortare_dupa_titlu_si_rating(cateva_recenzii):
    titluri = [r.titlu for r in storage.incarca_recenzii(sorteaza_dupa="titlu", descrescator=False)]
    assert titluri == ["Alien", "Batman", "Dune", "zelda"]  # 'zelda' mic nu ajunge primul
    ratinguri = [r.rating for r in storage.incarca_recenzii(sorteaza_dupa="rating")]
    assert ratinguri == [5, 4, 3, 2]


def test_filtrare_si_sortare_impreuna(cateva_recenzii):
    filme = storage.incarca_recenzii(tip="Film", sorteaza_dupa="rating")
    assert [r.titlu for r in filme] == ["Alien", "Batman"]


def test_camp_sortare_invalid(cateva_recenzii):
    with pytest.raises(ValueError):
        storage.incarca_recenzii(sorteaza_dupa="culoare")
