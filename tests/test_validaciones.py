import math
from datetime import date, timedelta

import pytest

from ecoclima import validaciones as v


@pytest.mark.parametrize(
    "funcion, minimo, maximo",
    [
        (v.validar_temperatura, -50, 50),
        (v.validar_humedad, 0, 100),
        (v.validar_viento, 0, 250),
        (v.validar_lluvia, 0, 800),
    ],
)
def test_limites_incluidos_y_excluidos(funcion, minimo, maximo):
    assert funcion(minimo) and funcion(maximo)
    assert not funcion(minimo - 0.01)
    assert not funcion(maximo + 0.01)


@pytest.mark.parametrize("malo", [math.nan, math.inf, -math.inf, True, "5", None])
def test_numeros_invalidos(malo):
    assert not v.validar_humedad(malo)


def test_entero_enorme_no_lanza_excepcion():
    assert v.validar_humedad(10**400) is False


@pytest.mark.parametrize(
    "funcion",
    [
        v.validar_temperatura,
        v.validar_humedad,
        v.validar_viento,
        v.validar_lluvia,
    ],
)
@pytest.mark.parametrize("malo", [math.nan, math.inf, -math.inf, True, False, "5", None, 10**400])
def test_valores_invalidos_en_todos_los_rangos(funcion, malo):
    assert funcion(malo) is False


@pytest.mark.parametrize(
    "zona, esperado",
    [
        ("Madrid Capital", True),
        ("Madrid", False),
        ("  ", False),
        ("", False),
        (None, False),
        ("  madrid capital  ", True),
        ("MADRID CAPITAL", True),
        (123, False),
        (["Madrid Capital"], False),
    ],
)
def test_zona(zona, esperado):
    assert v.validar_zona(zona) is esperado


@pytest.mark.parametrize(
    "fecha, esperado",
    [
        ("2026-11-24", True),
        ("2026-02-30", False),
        ("20261124", False),
        ("2026-W47-2", False),
        (" 2026-11-24", False),
        ("", False),
        (None, False),
        ("2021-01-01", True),
        ("2020-12-31", False),
        (date.today().isoformat(), True),
        ((date.today() + timedelta(days=1)).isoformat(), False),
    ],
)
def test_fecha(fecha, esperado):
    assert v.validar_fecha(fecha) is esperado


@pytest.mark.parametrize(
    "ciudad, esperado",
    [
        ("Alcalá de Henares", True),
        ("  San   Sebastián  ", True),
        ("Felipe II", True),
        ("A", False),
        ("a" * 81, False),
        ("Maaaaadrid", False),
        ("aaaa", False),
        ("Madrid123", False),
        ("", False),
        (None, False),
    ],
)
def test_ciudad(ciudad, esperado):
    assert v.validar_ciudad(ciudad) is esperado
