# Verificación del Nivel 2: salida estructurada (el modelo responde en JSON).
#   pytest tests/test_nivel_02.py -v

import pytest
from pydantic import ValidationError


@pytest.fixture(scope="module")
def nivel(cargar):
    return cargar("02_salida_estructurada.py")


# --- TODO [1]: el contrato de la respuesta del LLM ----------------------------

def tiene_campo(nivel):
    assert "id_cliente" in nivel.ExtraccionCliente.model_fields, \
        "TODO [1]: ExtraccionCliente necesita el campo id_cliente"


def test_todo_1_contrato_acepta_un_numero(nivel):
    tiene_campo(nivel)
    extraccion = nivel.ExtraccionCliente.model_validate_json('{"id_cliente": 7}')
    assert extraccion.id_cliente == 7


def test_todo_1_contrato_acepta_null(nivel):
    tiene_campo(nivel)
    extraccion = nivel.ExtraccionCliente.model_validate_json('{"id_cliente": null}')
    assert extraccion.id_cliente is None, \
        "TODO [1]: id_cliente debe aceptar null (usa Optional[int])"


def test_todo_1_campo_obligatorio(nivel):
    # Con "strict": True, el esquema exige que el campo esté siempre presente,
    # aunque su valor sea null. Por eso no lleva valor por defecto.
    tiene_campo(nivel)
    try:
        nivel.ExtraccionCliente.model_validate_json("{}")
    except ValidationError:
        return
    pytest.fail("TODO [1]: id_cliente no debe tener valor por defecto (quita el '= None')")


# --- TODO [2]: pedir la salida estructurada -----------------------------------

def test_todo_2_response_format(nivel, cliente_falso):
    falso = cliente_falso(nivel, '{"id_cliente": 7}')
    resultado = nivel.extraer("¿Quién es el cliente 7?")

    formato = (falso.llamada or {}).get("response_format")
    assert formato is not None, "TODO [2]: añade el argumento response_format"
    assert formato["type"] == "json_schema", "TODO [2]: el tipo debe ser 'json_schema'"
    esquema = formato["json_schema"]
    assert esquema["strict"] is True, "TODO [2]: usa \"strict\": True"
    assert esquema["schema"] == nivel.ExtraccionCliente.model_json_schema(), \
        "TODO [2]: el esquema debe salir del contrato: ExtraccionCliente.model_json_schema()"

    assert resultado == '{"id_cliente": 7}', "extraer() debe devolver el texto del modelo"


# --- TODO [3]: validar el JSON y decidir --------------------------------------

def test_todo_3_main_responde_con_el_cliente(nivel, cliente_falso, entrada_usuario, capsys):
    cliente_falso(nivel, '{"id_cliente": 2}')
    entrada_usuario("¿Quién es el cliente 2?")
    nivel.main()
    assert "Ana García" in capsys.readouterr().out, \
        "TODO [3]: valida el JSON con el contrato y llama a la herramienta"


def test_todo_3_main_sin_numero(nivel, cliente_falso, entrada_usuario, capsys):
    cliente_falso(nivel, '{"id_cliente": null}')
    entrada_usuario("Buenos días")
    nivel.main()
    assert "no menciona ningún número de cliente" in capsys.readouterr().out, \
        "TODO [3]: si id_cliente es None, avisa en lugar de llamar a la herramienta"


def test_todo_3_main_json_que_no_cumple(nivel, cliente_falso, entrada_usuario, capsys):
    cliente_falso(nivel, '{"cliente": "dos"}')
    entrada_usuario("¿Quién es el cliente 2?")
    nivel.main()   # no debe lanzar una excepción
    assert "no cumple el contrato" in capsys.readouterr().out, \
        "TODO [3]: captura ValidationError y muestra el error"


# --- Con el modelo real (se salta si LM Studio no está encendido) ------------

@pytest.mark.llm
def test_con_el_modelo_real_con_numero(nivel, servidor):
    texto = nivel.extraer("Dame los datos del cliente número 3")
    assert nivel.ExtraccionCliente.model_validate_json(texto).id_cliente == 3


@pytest.mark.llm
def test_con_el_modelo_real_sin_numero(nivel, servidor):
    texto = nivel.extraer("Buenos días")
    assert nivel.ExtraccionCliente.model_validate_json(texto).id_cliente is None
