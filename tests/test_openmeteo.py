from unittest.mock import Mock, call

import pytest
import openmeteo


def test_obtener_datos_historicos(monkeypatch):
    geocodificacion = Mock()
    geocodificacion.json.return_value = {
        "results": [{"latitude": 40.42, "longitude": -3.70}]
    }
    historico = Mock()
    historico.json.return_value = {"daily": {"time": ["2026-11-24"]}}
    peticion = Mock(side_effect=[geocodificacion, historico])
    monkeypatch.setattr(openmeteo.requests, "get", peticion)

    resultado = openmeteo.obtener_datos_openmeteo("Madrid", "2026-11-24", "2026-11-24")

    assert resultado == historico.json.return_value
    primera_url = peticion.call_args_list[0].args[0]
    segunda_url = peticion.call_args_list[1].args[0]
    assert primera_url == "https://geocoding-api.open-meteo.com/v1/search?name=Madrid"
    assert segunda_url.startswith("https://archive-api.open-meteo.com/v1/archive?")
    assert "latitude=40.42&longitude=-3.7" in segunda_url
    assert "start_date=2026-11-24&end_date=2026-11-24" in segunda_url
    assert peticion.call_count == 2


@pytest.mark.parametrize("respuesta_api", [{}, {"results": []}])
def test_zona_desconocida_no_consulta_el_historico(monkeypatch, capsys, respuesta_api):
    respuesta = Mock()
    respuesta.json.return_value = respuesta_api
    peticion = Mock(return_value=respuesta)
    monkeypatch.setattr(openmeteo.requests, "get", peticion)

    assert openmeteo.obtener_datos_openmeteo("Desconocida", "2026-11-24", "2026-11-24") is None
    assert peticion.call_args_list == [
        call("https://geocoding-api.open-meteo.com/v1/search?name=Desconocida")
    ]
    assert "No se encontraron datos para esa zona" in capsys.readouterr().out
