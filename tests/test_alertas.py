from alertas import hay_alerta_calor

def test_calor_supera_umbral():

    assert hay_alerta_calor(35, 30)
