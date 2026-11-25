from alertas import hay_alerta_calor, hay_alerta_lluvia, hay_alerta_viento


# Alertas de calor
def test_calor_inferior_umbral():
    assert hay_alerta_calor(39, 40) is False


def test_calor_igual_umbral():
    assert hay_alerta_calor(40, 40) is False


def test_calor_supera_umbral():
    assert hay_alerta_calor(41, 40) is True


# Alertas de viento
def test_viento_inferior_umbral():
    assert hay_alerta_viento(79, 80) is False


def test_viento_igual_umbral():
    assert hay_alerta_viento(80, 80) is False


def test_viento_supera_umbral():
    assert hay_alerta_viento(81, 80) is True


# Alertas de lluvia
def test_lluvia_inferior_umbral():
    assert hay_alerta_lluvia(49, 50) is False


def test_lluvia_igual_umbral():
    assert hay_alerta_lluvia(50, 50) is False


def test_lluvia_supera_umbral():
    assert hay_alerta_lluvia(51, 50) is True