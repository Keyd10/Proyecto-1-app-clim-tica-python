from validaciones import (
    validar_fecha,
    validar_humedad,
    validar_temperatura,
    validar_zona,
)


def test_acepta_humedad_del_65_por_ciento():
    assert validar_humedad(65) is True


def test_rechaza_humedad_del_110_por_ciento():
    assert validar_humedad(110) is False


def test_validar_temperatura_en_rango_y_fuera():
    assert validar_temperatura(-20) is True
    assert validar_temperatura(50) is True
    assert validar_temperatura(80) is False
    assert validar_temperatura(True) is False


def test_validar_zona():
    assert validar_zona("Madrid") is True
    assert validar_zona("   ") is False
    assert validar_zona("") is False


def test_validar_fecha():
    assert validar_fecha("2026-11-25") is True
    assert validar_fecha("2026-02-30") is False
    assert validar_fecha("25-11-2026") is False
