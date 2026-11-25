from validaciones import validar_humedad

def test_acepta_humedad_del_65_por_ciento():
    assert validar_humedad(65) is True

def test_rechaza_humedad_del_110_por_ciento():
    assert validar_humedad(110) is False
