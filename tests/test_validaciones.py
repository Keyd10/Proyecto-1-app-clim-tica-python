from validaciones import validar_humedad, validar_temperatura

def test_acepta_humedad_del_65_por_ciento():
    assert validar_humedad(65) is True

def test_rechaza_humedad_del_110_por_ciento():
    assert validar_humedad(110) is False

def test_temperatura_acepta_menos_20_grados():
    assert validar_temperatura(-20) is True

def test_temperatura_acepta_50_grados():
    assert validar_temperatura(50) is True

def test_temperatura_rechaza_menos_21_grados():
    assert validar_temperatura(-21) is False

def test_temperatura_rechaza_51_grados():
    assert validar_temperatura(51) is False