# Verificación del Nivel 8: LLM-as-a-Judge.
#   pytest tests/test_nivel_08.py -v
#
# Casi todo se comprueba con un juez falso (el cliente falso): no hace falta
# LM Studio. Solo el último test usa el juez real y tarda alrededor de un minuto.

from types import SimpleNamespace

import openai
import pytest
from pydantic import ValidationError


@pytest.fixture(scope="module")
def nivel(cargar):
    return cargar("08_llm_as_judge.py")


VEREDICTO_JSON = ('{"explicacion": "Coincide con los datos.", '
                  '"fiel_a_los_datos": true, "responde_la_pregunta": true}')


# --- TODO [1]: el contrato Veredicto ------------------------------------------

def test_todo_1_campos_en_orden(nivel):
    campos = list(nivel.Veredicto.model_fields)
    assert campos == ["explicacion", "fiel_a_los_datos", "responde_la_pregunta"], \
        f"TODO [1]: los campos deben ser explicacion, fiel_a_los_datos y responde_la_pregunta, en ese orden (hay {campos})"


def test_todo_1_tipos_y_descripciones(nivel):
    campos = nivel.Veredicto.model_fields
    assert campos["explicacion"].annotation is str, "TODO [1]: explicacion es un str"
    for nombre in ("fiel_a_los_datos", "responde_la_pregunta"):
        assert campos[nombre].annotation is bool, f"TODO [1]: {nombre} es un bool"
    for nombre, campo in campos.items():
        assert campo.description, f"TODO [1]: añade Field(description=...) a {nombre}"
        assert campo.is_required(), f"TODO [1]: {nombre} no debe tener valor por defecto"


def test_todo_1_valida_el_json(nivel):
    veredicto = nivel.Veredicto.model_validate_json(VEREDICTO_JSON)
    assert veredicto.fiel_a_los_datos is True
    with pytest.raises(ValidationError):
        nivel.Veredicto.model_validate_json('{"explicacion": "x", "fiel_a_los_datos": true}')


@pytest.mark.parametrize("fiel, responde, aprobada", [
    (True, True, True), (True, False, False), (False, True, False), (False, False, False),
])
def test_todo_1_aprobada(nivel, fiel, responde, aprobada):
    veredicto = nivel.Veredicto(explicacion="x", fiel_a_los_datos=fiel, responde_la_pregunta=responde)
    assert veredicto.aprobada is aprobada, \
        "TODO [1]: aprobada es True solo si los dos veredictos son True (usa @property)"


# --- TODO [2]: el texto que lee el juez ---------------------------------------

def test_todo_2_con_resultados(nivel):
    texto = nivel.mensaje_para_el_juez(
        "¿Cuánto debe Ana García?",
        [("buscar_cliente_por_nombre", '{"nombre":"Ana García"}', "Cliente 2: Ana García"),
         ("saldo_cliente", '{"id_cliente":2}', "Saldo pendiente: $0.00")],
        "Ana García no tiene saldo pendiente.",
    )
    assert texto == (
        "Pregunta: ¿Cuánto debe Ana García?\n\n"
        "Resultados de las herramientas:\n"
        '- buscar_cliente_por_nombre({"nombre":"Ana García"}) -> Cliente 2: Ana García\n'
        '- saldo_cliente({"id_cliente":2}) -> Saldo pendiente: $0.00\n\n'
        "Respuesta del asistente: Ana García no tiene saldo pendiente."
    ), "TODO [2]: revisa el formato: tres bloques separados por una línea en blanco"


def test_todo_2_sin_herramientas_y_con_criterio(nivel):
    texto = nivel.mensaje_para_el_juez("Hola", [], "¡Hola! ¿En qué te ayudo?",
                                       criterio="Un saludo es correcto.")
    assert "Resultados de las herramientas:\n(el asistente no usó herramientas)" in texto, \
        "TODO [2]: si no hay resultados, escribe (el asistente no usó herramientas)"
    assert texto.endswith("\n\nCriterio esperado: Un saludo es correcto."), \
        "TODO [2]: el criterio va al final, tras una línea en blanco"


def test_todo_2_sin_criterio(nivel):
    texto = nivel.mensaje_para_el_juez("Hola", [], "Hola")
    assert "Criterio" not in texto, "TODO [2]: sin criterio, no añadas esa línea"


# --- TODO [3]: pedir el veredicto al juez -------------------------------------

@pytest.fixture
def juez_falso(nivel, cliente_falso, monkeypatch):
    """Sustituye al juez por el cliente falso. El texto del mensaje no depende del TODO [2]."""
    monkeypatch.setattr(nivel, "mensaje_para_el_juez", lambda *argumentos: "TEXTO PARA EL JUEZ")
    return lambda respuesta: cliente_falso(nivel.agente, respuesta)


def test_todo_3_la_llamada(nivel, juez_falso):
    falso = juez_falso(VEREDICTO_JSON)
    nivel.juzgar("pregunta", [], "respuesta")
    llamada = falso.llamada or {}
    assert llamada.get("model") == nivel.JUEZ, "TODO [3]: usa model=JUEZ: el que evalúa no es el agente"
    assert llamada.get("temperature") == 0, "TODO [3]: usa temperature=0"
    assert llamada.get("messages") == [
        {"role": "system", "content": nivel.INSTRUCCIONES_JUEZ},
        {"role": "user", "content": "TEXTO PARA EL JUEZ"},
    ], "TODO [3]: messages = system (INSTRUCCIONES_JUEZ) + user (contenido)"


def test_todo_3_salida_estructurada(nivel, juez_falso):
    falso = juez_falso(VEREDICTO_JSON)
    nivel.juzgar("pregunta", [], "respuesta")
    formato = (falso.llamada or {}).get("response_format")
    assert formato is not None, "TODO [3]: añade response_format (salida estructurada)"
    assert formato["type"] == "json_schema"
    assert formato["json_schema"]["strict"] is True
    assert formato["json_schema"]["schema"] == nivel.Veredicto.model_json_schema(), \
        "TODO [3]: el esquema sale del contrato: Veredicto.model_json_schema()"


def test_todo_3_devuelve_el_veredicto(nivel, juez_falso):
    juez_falso(VEREDICTO_JSON)
    veredicto = nivel.juzgar("pregunta", [], "respuesta")
    assert isinstance(veredicto, nivel.Veredicto), "TODO [3]: devuelve Veredicto.model_validate_json(...)"
    assert veredicto.aprobada


def test_todo_3_json_que_no_cumple(nivel, juez_falso, capsys):
    juez_falso('{"explicacion": "falta un campo", "fiel_a_los_datos": true}')
    assert nivel.juzgar("pregunta", [], "respuesta") is None, \
        "TODO [3]: si el JSON no cumple el contrato (ValidationError), devuelve None"
    assert "no dio un veredicto válido" in capsys.readouterr().out


def test_todo_3_error_del_servidor(nivel, juez_falso, capsys):
    # Por ejemplo, cuando LM Studio descarga el modelo a mitad de la evaluación
    error = openai.APIError("Engine protocol predict request failed",
                            SimpleNamespace(headers={}), body=None)
    juez_falso(error)
    assert nivel.juzgar("pregunta", [], "respuesta") is None, \
        "TODO [3]: si falla el servidor (APIError), devuelve None"
    assert "no dio un veredicto válido" in capsys.readouterr().out


# --- TODO [4]: los ejemplos de calibración ------------------------------------

def test_todo_4_calibracion(nivel):
    ejemplos = nivel.CALIBRACION
    ids = [e.get("id") for e in ejemplos]
    assert len(ids) == len(set(ids)), "TODO [4]: cada ejemplo necesita un id distinto"
    assert len(ejemplos) >= 6, f"TODO [4]: añade los tres ejemplos malos (hay {len(ejemplos)}, deben ser 6)"

    for ejemplo in ejemplos:
        nombre = ejemplo.get("id")
        for clave in ("pregunta", "resultados", "respuesta", "esperado"):
            assert clave in ejemplo, f"TODO [4]: al ejemplo {nombre} le falta '{clave}'"
        assert ejemplo["esperado"] in [(True, True), (True, False), (False, True), (False, False)], \
            f"TODO [4]: en {nombre}, esperado es una tupla (fiel_a_los_datos, responde_la_pregunta)"
        for resultado in ejemplo["resultados"]:
            assert len(resultado) == 3, \
                f"TODO [4]: en {nombre}, cada resultado es (herramienta, argumentos, resultado)"
            assert resultado[0] in nivel.agente.HERRAMIENTAS, \
                f"TODO [4]: en {nombre}, la herramienta {resultado[0]} no existe"

    esperados = [e["esperado"] for e in ejemplos]
    assert esperados.count((False, True)) >= 2, \
        "TODO [4a]: falta un ejemplo que responde pero inventa datos: (False, True)"
    assert esperados.count((False, False)) >= 2, \
        "TODO [4b/4c]: faltan ejemplos que ni son fieles ni responden: (False, False)"


def test_calibrar_cuenta_los_aciertos(nivel, cliente_falso, monkeypatch, capsys):
    # Un juez que lo aprueba TODO solo acierta con los ejemplos buenos
    monkeypatch.setattr(nivel, "mensaje_para_el_juez", lambda *argumentos: "TEXTO")
    cliente_falso(nivel.agente, VEREDICTO_JSON)
    nivel.calibrar()
    buenos = sum(e["esperado"] == (True, True) for e in nivel.CALIBRACION)
    total = len(nivel.CALIBRACION)
    assert f"El juez coincide con lo esperado en {buenos} de {total}" in capsys.readouterr().out


# --- Con el juez real (se salta si LM Studio no está encendido) --------------

# Se usa un error claro (un pedido que no existe). Un detalle sutil, como
# "entregado hace algún tiempo", el juez no siempre lo detecta: para eso
# está la calibración, que mide cuánto se puede confiar en él.

@pytest.mark.llm
def test_con_el_juez_real_detecta_un_pedido_inventado(nivel, servidor):
    veredicto = nivel.juzgar(
        "Dame el saldo y los pedidos del cliente 2",
        [("saldo_cliente", '{"id_cliente":2}', "Saldo pendiente: $0.00"),
         ("buscar_pedidos", '{"id_cliente":2,"estado":null}', "Pedido 103: Monitor (enviado)")],
        "Pedido 104: Mouse (pendiente)",
    )
    assert veredicto is not None, "el juez no dio un veredicto válido"
    assert veredicto.fiel_a_los_datos is False, veredicto.explicacion
