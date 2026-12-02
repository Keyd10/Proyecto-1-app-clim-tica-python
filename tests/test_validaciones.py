import math

import pytest

import validaciones as v


@pytest.mark.parametrize(
    "funcion, minimo, maximo",
    [
        (v.validar_temperatura, -20, 50),
        (v.validar_humedad, 0, 100),
        (v.validar_viento, 0, 250),
        (v.validar_lluvia, 0, 100),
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


@pytest.mark.parametrize("zona, esperado", [("Madrid Capital", True), ("Madrid", False), ("  ", False), ("", False), (None, False)])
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
    ],
)
def test_fecha(fecha, esperado):
    assert v.validar_fecha(fecha) is esperado
