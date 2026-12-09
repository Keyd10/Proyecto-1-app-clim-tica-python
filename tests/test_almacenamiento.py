import json

import pytest

from ecoclima import almacenamiento as alm


def test_cargar_sin_archivo_devuelve_lista_vacia():
    assert alm.cargar_datos() == []


def test_cargar_json_corrupto(archivo_temporal):
    archivo_temporal.parent.mkdir(parents=True)
    archivo_temporal.write_text("{no es json", encoding="utf-8")
    with pytest.raises(ValueError):
        alm.cargar_datos()


def test_cargar_registros_invalidos(archivo_temporal):
    archivo_temporal.parent.mkdir(parents=True)
    archivo_temporal.write_text(json.dumps([{"fecha": 1}]), encoding="utf-8")
    with pytest.raises(ValueError):
        alm.cargar_datos()


def test_agregar_persiste(registro):
    datos = []
    assert alm.agregar_registro(datos, registro)
    assert alm.cargar_datos() == [registro]


def test_duplicado_ignora_mayusculas_y_espacios(registro):
    datos = []
    alm.agregar_registro(datos, registro)
    otro = {**registro, "zona": "  MADRID CAPITAL "}
    with pytest.raises(alm.RegistroDuplicadoError):
        alm.agregar_registro(datos, otro)
    assert len(datos) == 1


def test_sesion_desactualizada_conserva_el_alta_anterior(registro):
    sesion_a = alm.cargar_datos()
    sesion_b = alm.cargar_datos()
    assert alm.agregar_registro(sesion_a, registro)
    assert not alm.agregar_registro(sesion_b, {**registro, "zona": "Sierra Norte"})
    assert alm.cargar_datos() == [registro]


def test_modificar_a_duplicado_falla(registro):
    datos = []
    alm.agregar_registro(datos, registro)
    alm.agregar_registro(datos, {**registro, "zona": "Sierra Norte"})
    with pytest.raises(alm.RegistroDuplicadoError):
        alm.modificar_registro(datos, 1, "zona", "madrid capital")
    assert datos[1]["zona"] == "Sierra Norte"


def test_modificar_campo_desconocido(registro):
    datos = [registro]
    with pytest.raises(ValueError):
        alm.modificar_registro(datos, 0, "color", "rojo")


def test_modificar_indice_fuera_de_rango(registro):
    with pytest.raises(IndexError):
        alm.modificar_registro([registro], 5, "zona", "X")


def test_borrar(registro):
    datos = []
    alm.agregar_registro(datos, registro)
    assert alm.borrar_registro(datos, 0)
    assert datos == [] and alm.cargar_datos() == []


def test_fallo_de_guardado_no_altera_memoria(registro, monkeypatch):
    datos = [registro]
    monkeypatch.setattr(alm, "guardar_datos", lambda _d: False)
    assert alm.borrar_registro(datos, 0) is False
    assert datos == [registro]


def test_guardar_rechaza_nan(registro):
    assert alm.guardar_datos([{**registro, "lluvia": float("nan")}]) is False
    assert not alm.ARCHIVO_DATOS.exists()


def test_filtrar_por_zona(registro):
    datos = [registro, {**registro, "zona": "Sierra Norte"}]
    assert alm.filtrar_por_zona(datos, " madrid capital ") == [registro]


def test_cargar_sin_permiso_lanza_error(archivo_temporal, monkeypatch):
    def denegar_lectura(*args, **kwargs):
        raise PermissionError("Permiso de lectura denegado")

    monkeypatch.setattr(type(archivo_temporal), "open", denegar_lectura)
    with pytest.raises(PermissionError, match="Permiso de lectura denegado"):
        alm.cargar_datos()


@pytest.mark.parametrize(
    "operacion, argumentos",
    [
        (alm.agregar_registro, ({"fecha": "2026-11-25", "zona": "Madrid Capital"},)),
        (alm.modificar_registro, (0, "temperatura", 20)),
        (alm.borrar_registro, (0,)),
    ],
)
def test_fallo_al_reemplazar_conserva_disco_y_memoria(
    archivo_temporal, registro, monkeypatch, capsys, operacion, argumentos
):
    datos = [registro.copy()]
    assert alm.guardar_datos(datos)
    contenido_anterior = archivo_temporal.read_bytes()

    def denegar_reemplazo(*args, **kwargs):
        raise PermissionError("Permiso de escritura denegado")

    monkeypatch.setattr(type(archivo_temporal), "replace", denegar_reemplazo)

    assert operacion(datos, *argumentos) is False
    assert datos == [registro]
    assert archivo_temporal.read_bytes() == contenido_anterior
    assert not archivo_temporal.with_suffix(".tmp").exists()
    assert "Permiso de escritura denegado" in capsys.readouterr().out


def test_arranque_con_json_corrupto_conserva_el_archivo(
    archivo_temporal, monkeypatch, capsys
):
    from ecoclima.consola import main

    archivo_temporal.parent.mkdir(parents=True)
    contenido = b"{json corrupto"
    archivo_temporal.write_bytes(contenido)

    def entrada_inesperada(*args):
        pytest.fail("El menú debe quedar inactivo tras un error de carga")

    monkeypatch.setattr("builtins.input", entrada_inesperada)
    main.main()

    salida = capsys.readouterr().out
    assert "No se pudieron cargar los datos" in salida
    assert "datos corruptos" in salida
    assert archivo_temporal.read_bytes() == contenido
