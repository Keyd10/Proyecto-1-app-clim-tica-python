import almacenamiento
import main
import validaciones


def simular_entradas(monkeypatch, *entradas):
    iterador = iter(entradas)
    monkeypatch.setattr("builtins.input", lambda _prompt="": next(iterador))


def test_pedir_numero_acepta_coma_y_reintenta(monkeypatch, capsys):
    simular_entradas(monkeypatch, "abc", "200", "12,5")
    assert main.pedir_numero("T: ", validaciones.validar_temperatura, "temperatura") == 12.5
    salida = capsys.readouterr().out
    assert "número válido" in salida and "Debe estar entre -20 y 50" in salida


def test_pedir_fecha_reintenta(monkeypatch):
    simular_entradas(monkeypatch, "2026-13-01", "2026-11-24")
    assert main.pedir_fecha() == "2026-11-24"


def test_registrar_dato_completo(monkeypatch):
    datos = []
    simular_entradas(monkeypatch, "2026-11-24", "Madrid Capital", "12", "60", "10", "0", "n")
    main.registrar_dato(datos)
    assert datos[0]["temperatura"] == 12.0
    assert almacenamiento.cargar_datos() == datos


def test_registrar_duplicado_corta_antes_de_pedir_numeros(monkeypatch, registro, capsys):
    datos = []
    almacenamiento.agregar_registro(datos, registro)
    simular_entradas(monkeypatch, "2026-11-24", "madrid capital", "n")  # sin solicitar campos numéricos
    main.registrar_dato(datos)
    assert "Ya existe" in capsys.readouterr().out
    assert len(datos) == 1


def test_modificar_temperatura(monkeypatch, registro):
    datos = []
    almacenamiento.agregar_registro(datos, registro)
    simular_entradas(monkeypatch, "1", "3", "20")
    main.modificar_registro(datos)
    assert datos[0]["temperatura"] == 20.0
    assert almacenamiento.cargar_datos() == datos


def test_borrar_cancelado(monkeypatch, registro):
    datos = [registro]
    simular_entradas(monkeypatch, "1", "n")
    main.borrar_registro(datos)
    assert datos == [registro]


def test_main_sale_con_7(monkeypatch, capsys):
    simular_entradas(monkeypatch, "9", "7")
    main.main()
    salida = capsys.readouterr().out
    assert "Opción no válida" in salida and "Hasta pronto" in salida


def test_borrar_confirmado_persiste(monkeypatch, registro):
    datos = []
    assert almacenamiento.agregar_registro(datos, registro)
    simular_entradas(monkeypatch, "1", "s")

    main.borrar_registro(datos)

    assert datos == []
    assert almacenamiento.cargar_datos() == []


def test_arranque_sin_permiso_de_lectura(archivo_temporal, monkeypatch, capsys):
    def denegar_lectura(*args, **kwargs):
        raise PermissionError("Permiso de lectura denegado")

    monkeypatch.setattr(type(archivo_temporal), "open", denegar_lectura)
    simular_entradas(monkeypatch)

    main.main()

    salida = capsys.readouterr().out
    assert "No se pudieron cargar los datos" in salida
    assert "Permiso de lectura denegado" in salida
    assert "Selecciona una opción" not in salida
