from alertas import hay_alerta_calor

def test_calor_supera_umbral():

    assert hay_alerta_calor(41, 40)
