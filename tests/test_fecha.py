from validaciones import validar_fecha


def test_fecha_acepta_formato_correcto():
    assert validar_fecha("2026-11-25") is True

def test_fecha_rechaza_dia_inexistente():
    assert validar_fecha("2026-02-30") is False

def test_fecha_rechaza_formato_dia_mes_anio():
    assert validar_fecha("25/11/2026") is False

def test_fecha_rechaza_mes_y_dia_sin_cero_inicial():
    assert validar_fecha("2026-1-2") is False

