import pytest

from ecoclima import alertas


@pytest.mark.parametrize(
    "detectar_alerta, umbral",
    [
        (alertas.hay_alerta_calor, 35),
        (alertas.hay_alerta_viento, 70),
        (alertas.hay_alerta_lluvia, 30),
    ],
)
@pytest.mark.parametrize(
    "diferencia, alerta_esperada",
    [(-1, False), (-0.01, False), (0, False), (0.01, True), (1, True)],
)
def test_alerta_solo_si_supera_el_umbral(detectar_alerta, umbral, diferencia, alerta_esperada):
    assert detectar_alerta(umbral + diferencia, umbral) is alerta_esperada


@pytest.mark.parametrize(
    "verificar, limite",
    [
        (alertas.verificar_alerta_calor, 35),
        (alertas.verificar_alerta_calor_extremo, 38),
        (alertas.verificar_alerta_viento, 70),
        (alertas.verificar_alerta_lluvia, 30),
    ],
)
def test_verificar_alerta_con_umbral_del_proyecto(verificar, limite):
    assert verificar(limite - 0.1) is False
    assert verificar(limite) is False
    assert verificar(limite + 0.1) is True


@pytest.mark.parametrize(
    "medicion, esperadas",
    [
        ({}, []),
        ({"humedad": 85, "zona": "Madrid Capital"}, []),
        ({"temperatura": 0, "viento": -5, "lluvia": 0}, []),
        ({"temperatura": 35, "viento": 70, "lluvia": 30}, []),
        ({"temperatura": 36, "viento": 71, "lluvia": 31}, ["Calor", "Viento", "Lluvia"]),
        ({"temperatura": None, "viento": 71}, ["Viento"]),
        ({"temperatura": 38}, ["Calor"]),
        (
            {"temperatura": 38.1, "viento": 71, "lluvia": 31},
            ["Calor", "Calor extremo para trabajadores", "Viento", "Lluvia"],
        ),
    ],
)
def test_evaluar_alertas(medicion, esperadas):
    assert alertas.evaluar_alertas(medicion) == esperadas


@pytest.mark.parametrize("valor_no_numerico", [None, "40", "75", [], {}])
def test_evaluar_alertas_ignora_tipos_no_numericos(valor_no_numerico):
    medicion = {
        "temperatura": valor_no_numerico,
        "viento": valor_no_numerico,
        "lluvia": valor_no_numerico,
    }
    assert alertas.evaluar_alertas(medicion) == []
