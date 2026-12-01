"""Pruebas unitarias para el módulo almacenamiento."""

import pytest

import almacenamiento


@pytest.fixture
def archivo_temporal(tmp_path, monkeypatch):
    """Redirige ARCHIVO_DATOS a un archivo JSON temporal aislado por test."""
    ruta_temp = tmp_path / "datos_meteorologicos.json"
    monkeypatch.setattr(almacenamiento, "ARCHIVO_DATOS", ruta_temp)
    return ruta_temp


@pytest.fixture
def registros_base():
    """Devuelve una lista de registros meteorológicos válidos de ejemplo."""
    return [
        {
            "fecha": "2026-05-10",
            "zona": "Centro",
            "temperatura": 21.5,
            "humedad": 55,
            "viento": 12.0,
            "lluvia": 0.0,
        },
        {
            "fecha": "2026-05-11",
            "zona": "Norte",
            "temperatura": 17.0,
            "humedad": 70,
            "viento": 20.5,
            "lluvia": 4.2,
        },
    ]


def test_cargar_datos_archivo_inexistente_devuelve_lista_vacia(archivo_temporal):
    assert not archivo_temporal.exists()
    assert almacenamiento.cargar_datos() == []


def test_guardar_y_cargar_datos_validos(archivo_temporal, registros_base):
    assert almacenamiento.guardar_datos(registros_base) is True
    assert archivo_temporal.exists()

    cargados = almacenamiento.cargar_datos()
    assert cargados == registros_base


@pytest.mark.parametrize(
    "contenido_corrupto",
    [
        "{json mal formado",
        '{"fecha": "2026-05-10", "zona": "Centro"}',
        '["no_es_diccionario"]',
        '[{"fecha": 123, "zona": "Centro"}]',
        '[{"fecha": "2026-05-10"}]',
    ],
)
def test_cargar_datos_corruptos_o_invalidos_lanza_value_error_y_no_sobrescribe(
    archivo_temporal, contenido_corrupto
):
    archivo_temporal.write_text(contenido_corrupto, encoding="utf-8")
    contenido_original = archivo_temporal.read_text(encoding="utf-8")

    with pytest.raises(ValueError):
        almacenamiento.cargar_datos()

    assert archivo_temporal.read_text(encoding="utf-8") == contenido_original


def test_detectar_duplicados_insensible_a_mayusculas_y_espacios(registros_base):
    assert almacenamiento.existe_duplicado(registros_base, "2026-05-10", "  centro ") is True
    assert almacenamiento.existe_duplicado(registros_base, "2026-05-10", "Sur") is False
    assert (
        almacenamiento.existe_duplicado(
            registros_base, "2026-05-10", "CENTRO", excluir_indice=0
        )
        is False
    )


def test_agregar_registro_duplicado_lanza_error_y_conserva_historico(
    archivo_temporal, registros_base
):
    almacenamiento.guardar_datos(registros_base)
    historico = list(registros_base)

    duplicado = {
        "fecha": "2026-05-10",
        "zona": "  CENTRO  ",
        "temperatura": 25.0,
        "humedad": 40,
        "viento": 5.0,
        "lluvia": 0.0,
    }

    with pytest.raises(almacenamiento.RegistroDuplicadoError):
        almacenamiento.agregar_registro(historico, duplicado)

    assert len(historico) == 2
    assert almacenamiento.cargar_datos() == registros_base


def test_modificar_y_borrar_registro_conservan_historico_si_falla_guardado(
    archivo_temporal, registros_base, monkeypatch
):
    almacenamiento.guardar_datos(registros_base)
    historico = list(registros_base)

    with monkeypatch.context() as mp:
        mp.setattr(almacenamiento, "guardar_datos", lambda _datos: False)

        assert almacenamiento.modificar_registro(historico, 0, "temperatura", 99.0) is False
        assert historico[0]["temperatura"] == 21.5

        assert almacenamiento.borrar_registro(historico, 1) is False
        assert len(historico) == 2

    assert almacenamiento.cargar_datos() == registros_base


def test_guardar_datos_error_escritura_conserva_archivo_previo(
    archivo_temporal, registros_base, monkeypatch
):
    almacenamiento.guardar_datos(registros_base)
    contenido_previo = archivo_temporal.read_text(encoding="utf-8")

    def romper_replace(self, target):
        raise OSError("Permiso denegado al reemplazar archivo")

    monkeypatch.setattr(type(archivo_temporal), "replace", romper_replace)

    assert almacenamiento.guardar_datos([]) is False
    assert archivo_temporal.read_text(encoding="utf-8") == contenido_previo
