# Verificación del Nivel 5: tool calling y el bucle del agente.
#   pytest tests/test_nivel_05.py -v

from types import SimpleNamespace

import pytest


@pytest.fixture(scope="module")
def nivel(cargar):
    return cargar("05_tool_calling.py")


def peticion(nombre, argumentos, id_llamada="llamada_1"):
    # Una petición de herramienta suelta, como las de mensaje.tool_calls
    return SimpleNamespace(id=id_llamada, type="function",
                           function=SimpleNamespace(name=nombre, arguments=argumentos))


# --- TODO [1]: la lista TOOLS -------------------------------------------------

def test_todo_1_una_entrada_por_herramienta(nivel):
    nombres = [t.get("function", {}).get("name") for t in nivel.TOOLS]
    assert sorted(nombres) == sorted(nivel.HERRAMIENTAS), \
        "TODO [1]: TOOLS debe tener un elemento por herramienta del registro"


def test_todo_1_formato_de_cada_herramienta(nivel):
    assert nivel.TOOLS, "TODO [1]: TOOLS está vacía"
    for tool in nivel.TOOLS:
        assert tool["type"] == "function", 'TODO [1]: cada elemento lleva "type": "function"'
        funcion = tool["function"]
        _, contrato, descripcion = nivel.HERRAMIENTAS[funcion["name"]]
        assert funcion["description"] == descripcion, \
            f'TODO [1]: "description" de {funcion["name"]} debe ser la descripción del registro'
        assert funcion["parameters"] == contrato.model_json_schema(), \
            f'TODO [1]: "parameters" de {funcion["name"]} debe ser contrato.model_json_schema()'


# --- TODO [2]: ejecutar una petición de herramienta ---------------------------

def test_todo_2_argumentos_validos(nivel):
    assert nivel.ejecutar_herramienta(peticion("buscar_cliente", '{"id_cliente": 2}')) == "Ana García"
    assert nivel.ejecutar_herramienta(
        peticion("buscar_pedidos", '{"id_cliente": 1, "estado": "pendiente"}')
    ) == "Pedido 102: Mouse (pendiente)"


@pytest.mark.parametrize("nombre, argumentos, campo", [
    ("buscar_cliente", '{"id_cliente": 0}', "id_cliente"),
    ("saldo_cliente", '{"id_cliente": "3"}', "id_cliente"),
    ("buscar_pedidos", '{"id_cliente": 1, "estado": "cancelado"}', "estado"),
])
def test_todo_2_argumentos_no_validos(nivel, nombre, argumentos, campo):
    # No debe lanzar una excepción: el error se devuelve como texto para el modelo
    resultado = nivel.ejecutar_herramienta(peticion(nombre, argumentos))
    assert isinstance(resultado, str) and resultado.startswith("Error: argumentos no válidos"), \
        "TODO [2]: captura ValidationError y devuelve 'Error: argumentos no válidos (...)'"
    assert campo in resultado, f"TODO [2]: el texto del error debe nombrar el campo ({campo})"


# --- TODO [3]: enviar las herramientas y reconocer la respuesta final ---------

def test_todo_3_respuesta_final_sin_herramientas(nivel, cliente_falso):
    falso = cliente_falso(nivel, "Hola, ¿en qué puedo ayudarte?")
    respuesta = nivel.agente("Buenos días")
    assert falso.llamada.get("tools") == nivel.TOOLS, "TODO [3a]: añade tools=TOOLS a la llamada"
    assert respuesta == "Hola, ¿en qué puedo ayudarte?", \
        "TODO [3b]: si no hay tool_calls, devuelve mensaje.content"
    assert len(falso.llamadas) == 1


# --- TODO [4] y [5]: el historial de la conversación con herramientas ---------

def test_todo_4_guarda_la_peticion_del_modelo(nivel, cliente_falso, pide_herramientas):
    falso = cliente_falso(nivel, [
        pide_herramientas(("buscar_cliente", '{"id_cliente": 2}')),
        "El cliente 2 es Ana García.",
    ])
    assert nivel.agente("¿Quién es el cliente 2?") == "El cliente 2 es Ana García."
    assert len(falso.llamadas) == 2, "tras ejecutar la herramienta hay que volver a llamar al modelo"

    mensajes = falso.llamadas[1]["messages"]
    assert len(mensajes) >= 3 and mensajes[2].get("role") == "assistant", \
        "TODO [4]: añade el mensaje del modelo (rol assistant) al historial"
    assert mensajes[2].get("tool_calls") == [{
        "id": "llamada_1",
        "type": "function",
        "function": {"name": "buscar_cliente", "arguments": '{"id_cliente": 2}'},
    }], "TODO [4]: tool_calls debe tener un diccionario por petición (id, type, function)"


def test_todo_5_guarda_el_resultado(nivel, cliente_falso, pide_herramientas):
    falso = cliente_falso(nivel, [
        pide_herramientas(("buscar_cliente", '{"id_cliente": 2}')),
        "El cliente 2 es Ana García.",
    ])
    nivel.agente("¿Quién es el cliente 2?")
    mensajes = falso.llamadas[1]["messages"]
    assert len(mensajes) == 4, \
        "TODO [5]: en la 2.ª vuelta se envían 4 mensajes (system, user, assistant, tool)"
    assert mensajes[3] == {"role": "tool", "tool_call_id": "llamada_1", "content": "Ana García"}, \
        'TODO [5]: añade {"role": "tool", "tool_call_id": llamada.id, "content": resultado}'


def test_todo_5_varias_herramientas_a_la_vez(nivel, cliente_falso, pide_herramientas):
    falso = cliente_falso(nivel, [
        pide_herramientas(("saldo_cliente", '{"id_cliente": 3}'),
                          ("buscar_pedidos", '{"id_cliente": 3}')),
        "Debe $320.50 y tiene dos pedidos pendientes.",
    ])
    nivel.agente("¿Cuánto debe el cliente 3 y qué pedidos tiene?")
    mensajes = falso.llamadas[1]["messages"]
    assert len(mensajes[2]["tool_calls"]) == 2, "TODO [4]: guarda TODAS las peticiones"
    resultados = [m for m in mensajes if m["role"] == "tool"]
    assert [r["tool_call_id"] for r in resultados] == ["llamada_1", "llamada_2"], \
        "TODO [5]: un mensaje tool por cada petición, con su propio tool_call_id"
    assert resultados[0]["content"] == "Saldo pendiente: $320.50"


def test_el_error_llega_al_modelo(nivel, cliente_falso, pide_herramientas):
    # Si los argumentos no valen, el error es el "resultado" que ve el modelo
    falso = cliente_falso(nivel, [
        pide_herramientas(("buscar_cliente", '{"id_cliente": 0}')),
        "El número de cliente no es válido.",
    ])
    nivel.agente("¿Quién es el cliente 0?")
    assert falso.llamadas[1]["messages"][3]["content"].startswith("Error: argumentos no válidos")


def test_para_tras_max_vueltas(nivel, cliente_falso, pide_herramientas):
    # Un modelo que nunca deja de pedir herramientas no debe colgar el programa
    falso = cliente_falso(nivel, pide_herramientas(("buscar_cliente", '{"id_cliente": 1}')))
    respuesta = nivel.agente("¿Quién es el cliente 1?")
    assert len(falso.llamadas) == nivel.MAX_VUELTAS
    assert "no terminó" in respuesta


def test_main(nivel, cliente_falso, pide_herramientas, entrada_usuario, capsys):
    cliente_falso(nivel, [
        pide_herramientas(("saldo_cliente", '{"id_cliente": 1}')),
        "El cliente 1 debe $150.00.",
    ])
    entrada_usuario("¿Cuánto debe el cliente 1?")
    nivel.main()
    salida = capsys.readouterr().out
    assert "[Vuelta 1] El modelo pide: saldo_cliente" in salida
    assert "El cliente 1 debe $150.00." in salida


# --- Con el modelo real (se salta si LM Studio no está encendido) ------------

@pytest.mark.llm
def test_con_el_modelo_real_usa_la_herramienta(nivel, servidor, capsys):
    respuesta = nivel.agente("¿Cuánto debe el cliente 3?")
    assert "saldo_cliente" in capsys.readouterr().out, "el modelo debía llamar a saldo_cliente"
    assert "320.5" in respuesta


@pytest.mark.llm
def test_con_el_modelo_real_sin_herramientas(nivel, servidor, capsys):
    respuesta = nivel.agente("Buenos días")
    assert "[Vuelta" not in capsys.readouterr().out, "un saludo no necesita herramientas"
    assert respuesta
