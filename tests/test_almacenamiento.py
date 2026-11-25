import json
import pytest
import almacenamiento


@pytest.fixture
def archivo_prueba(tmp_path, monkeypatch):
    ruta = tmp_path / 'datos_meteorologicos.json'
    monkeypatch.setattr(almacenamiento, 'ARCHIVO_DATOS', ruta)
    return ruta


DATOS = [{'fecha': '2026-11-25', 'zona': 'Madrid'}]


def test_archivo_inexistente(archivo_prueba):
    assert almacenamiento.cargar_datos() == []


def test_guardar_datos(archivo_prueba):
    assert almacenamiento.guardar_datos(DATOS) is True
    assert json.loads(archivo_prueba.read_text(encoding='utf-8')) == DATOS


def test_cargar_datos(archivo_prueba):
    archivo_prueba.write_text(json.dumps(DATOS), encoding='utf-8')
    assert almacenamiento.cargar_datos() == DATOS


def test_conservar_historico(archivo_prueba):
    assert almacenamiento.guardar_datos(DATOS)
    datos = almacenamiento.cargar_datos()
    datos.append({'fecha': '2026-11-26', 'zona': 'Madrid'})
    assert almacenamiento.guardar_datos(datos)
    assert almacenamiento.cargar_datos() == datos


def test_json_corrupto(archivo_prueba):
    archivo_prueba.write_text('JSON incorrecto', encoding='utf-8')
    with pytest.raises(json.JSONDecodeError):
        almacenamiento.cargar_datos()
    assert archivo_prueba.read_text(encoding='utf-8') == 'JSON incorrecto'


@pytest.mark.parametrize('contenido', ['{}', '[1]', '[{"fecha": 1, "zona": "Madrid"}]', '[{"fecha": "2026-11-25"}]'])
def test_estructura_invalida(archivo_prueba, contenido):
    archivo_prueba.write_text(contenido, encoding='utf-8')
    with pytest.raises(ValueError):
        almacenamiento.cargar_datos()


@pytest.mark.parametrize('fecha,zona,esperado', [
    ('2026-11-25', 'Madrid', True),
    ('2026-11-25', ' MADRID ', True),
    ('2026-11-26', 'Madrid', False),
    ('2026-11-25', 'Getafe', False),
])
def test_existe_duplicado(fecha, zona, esperado):
    assert almacenamiento.existe_duplicado(DATOS, fecha, zona) is esperado


def test_lista_vacia():
    assert almacenamiento.existe_duplicado([], '2026-11-25', 'Madrid') is False


@pytest.mark.parametrize('valor', [{1, 2}, float('nan'), float('inf')])
def test_guardado_fallido(archivo_prueba, valor):
    assert almacenamiento.guardar_datos(DATOS)
    original = archivo_prueba.read_bytes()
    assert almacenamiento.guardar_datos([{'valor': valor}]) is False
    assert archivo_prueba.read_bytes() == original
    assert not archivo_prueba.with_suffix('.tmp').exists()
