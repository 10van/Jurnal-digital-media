from src.models import Validator


def test_titlu_gol_respins():
    assert Validator.valideaza_recenzie("Film", "  ", 4) != []


def test_cont_invalid_respins():
    assert Validator.valideaza_cont("", "123") != []


def test_review_prea_lung_respins():
    assert Validator.valideaza_recenzie("Film", "Dune", 4, "Villeneuve", "a" * 1001) != []


def test_review_la_limita_acceptat():
    assert Validator.valideaza_recenzie("Film", "Dune", 4, "Villeneuve", "a" * 1000) == []
