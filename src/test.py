from src.models import Validator


def test_titlu_gol_respins():
    assert Validator.valideaza_recenzie("Film", "  ", 4) != []


def test_cont_invalid_respins():
    assert Validator.valideaza_cont("", "123") != []
