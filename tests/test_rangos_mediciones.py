import pytest

from validaciones import validar_humedad, validar_lluvia, validar_viento


@pytest.mark.parametrize(
    "validar, minimo, maximo",
    [
        (validar_humedad, 0, 100),
        (validar_lluvia, 0, 100),
        (validar_viento, 0, 250),
    ],
)
def test_limites_de_medicion(validar, minimo, maximo):
    assert validar(minimo) is True
    assert validar(maximo) is True
    assert validar(maximo - 0.5) is True
    assert validar(minimo - 0.1) is False
    assert validar(maximo + 0.1) is False


@pytest.mark.parametrize("validar", [validar_humedad, validar_lluvia, validar_viento])
@pytest.mark.parametrize("valor", ["hola", True, float("nan"), float("inf"), float("-inf")])
def test_rechaza_valores_invalidos(validar, valor):
    assert validar(valor) is False
