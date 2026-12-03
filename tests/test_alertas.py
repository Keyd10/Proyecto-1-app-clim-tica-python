import pytest

import alertas


@pytest.mark.parametrize(
    "detectar_alerta, umbral",
    [
        (alertas.hay_alerta_calor, 35),
        (alertas.hay_alerta_viento, 70),
        (alertas.hay_alerta_lluvia, 30),
    ],
)
@pytest.mark.parametrize("diferencia, alerta_esperada", [(-1, False), (0, False), (1, True)])
def test_alerta_solo_si_supera_el_umbral(detectar_alerta, umbral, diferencia, alerta_esperada):
    assert detectar_alerta(umbral + diferencia, umbral) is alerta_esperada


@pytest.mark.parametrize(
    "medicion, esperadas",
    [
        ({"temperatura": 35, "viento": 70, "lluvia": 30}, []),
        ({"temperatura": 36, "viento": 71, "lluvia": 31}, ["Calor", "Viento", "Lluvia"]),
        ({"temperatura": None, "viento": 71}, ["Viento"]),
    ],
)
def test_evaluar_alertas(medicion, esperadas):
    assert alertas.evaluar_alertas(medicion) == esperadas
