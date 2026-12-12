# Verificación del Nivel 1: agente básico (LLM + contrato + herramienta).
#   pytest tests/test_nivel_01.py -v

import pytest
from pydantic import ValidationError


@pytest.fixture(scope="module")
def nivel(cargar):
    return cargar("01_agente_basico.py")


# --- TODO [1]: el contrato --------------------------------------------------

def tiene_campo(nivel):
    assert "id_cliente" in nivel.BuscarClienteInput.model_fields, \
        "TODO [1]: el contrato BuscarClienteInput necesita el campo id_cliente"


def test_todo_1_contrato_acepta_un_numero(nivel):
    tiene_campo(nivel)
    assert nivel.BuscarClienteInput(id_cliente=2).id_cliente == 2


def test_todo_1_contrato_rechaza_texto(nivel):
    tiene_campo(nivel)
    with pytest.raises(ValidationError, match="id_cliente"):
        nivel.BuscarClienteInput(id_cliente="dos")


# --- TODO [2]: la herramienta -----------------------------------------------

def test_todo_2_herramienta_encuentra_cliente(nivel):
    entrada = nivel.BuscarClienteInput(id_cliente=2)
    assert nivel.buscar_cliente(entrada) == "Ana García", \
        "TODO [2]: buscar_cliente debe devolver el nombre del cliente"


def test_todo_2_herramienta_cliente_inexistente(nivel):
    entrada = nivel.BuscarClienteInput(id_cliente=99)
    assert nivel.buscar_cliente(entrada) == "Cliente no encontrado", \
        "TODO [2]: si el cliente no existe, devuelve 'Cliente no encontrado'"


# --- TODO [3]: la llamada al LLM --------------------------------------------

def test_todo_3_llamada_al_modelo(nivel, cliente_falso):
    falso = cliente_falso(nivel, " 2\n")
    resultado = nivel.extraer_id("¿Quién es el cliente 2?")

    argumentos = falso.llamada
    assert argumentos is not None, "TODO [3]: llama a client.chat.completions.create(...)"
    assert argumentos.get("temperature") == 0, \
        "TODO [3]: usa temperature=0 para que el modelo responda siempre igual"

    mensajes = argumentos["messages"]
    assert mensajes[0]["role"] == "system", "TODO [3]: el primer mensaje debe ser el de sistema"
    assert sum(m["role"] == "assistant" for m in mensajes) >= 2, \
        "TODO [3]: añade al menos dos ejemplos few-shot (pares user / assistant)"
    assert mensajes[-1] == {"role": "user", "content": "¿Quién es el cliente 2?"}, \
        "TODO [3]: el último mensaje debe ser la pregunta del usuario"

    assert resultado == "2", "TODO [3]: devuelve el texto del modelo sin espacios (.strip())"


# --- TODO [4]: unir las piezas en main() --------------------------------------

def test_todo_4_main_responde_con_el_cliente(nivel, cliente_falso, entrada_usuario, capsys):
    cliente_falso(nivel, "2")
    entrada_usuario("¿Quién es el cliente 2?")
    nivel.main()
    assert "Ana García" in capsys.readouterr().out, \
        "TODO [4]: convierte el texto a int, valida con el contrato y llama a la herramienta"


def test_todo_4_main_avisa_si_no_es_un_numero(nivel, cliente_falso, entrada_usuario, capsys):
    cliente_falso(nivel, "No sé")
    entrada_usuario("Hola")
    nivel.main()   # no debe lanzar una excepción
    assert "no devolvió un número de cliente válido" in capsys.readouterr().out, \
        "TODO [4]: captura ValueError y ValidationError y muestra el aviso"


# --- Con el modelo real (se salta si LM Studio no está encendido) ------------

@pytest.mark.llm
def test_con_el_modelo_real(nivel, servidor):
    assert nivel.extraer_id("Necesito los datos del cliente 3") == "3"
