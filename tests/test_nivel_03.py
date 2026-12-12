# Verificación del Nivel 3: reintento con el error de validación (autocorrección).
#   pytest tests/test_nivel_03.py -v

import pytest
from pydantic import ValidationError


@pytest.fixture(scope="module")
def nivel(cargar):
    return cargar("03_reintento_validacion.py")


# --- TODO [1]: el contrato estricto -------------------------------------------

def tiene_campo(nivel):
    assert "id_cliente" in nivel.ExtraccionCliente.model_fields, \
        "TODO [1]: ExtraccionCliente necesita el campo id_cliente"


def rechaza(nivel, texto_json):
    try:
        nivel.ExtraccionCliente.model_validate_json(texto_json)
    except ValidationError:
        return True
    return False


def test_todo_1_acepta_un_numero_y_null(nivel):
    tiene_campo(nivel)
    assert nivel.ExtraccionCliente.model_validate_json('{"id_cliente": 7}').id_cliente == 7
    assert nivel.ExtraccionCliente.model_validate_json('{"id_cliente": null}').id_cliente is None, \
        "TODO [1]: id_cliente debe aceptar null (Optional)"


def test_todo_1_rechaza_numero_como_texto(nivel):
    tiene_campo(nivel)
    assert rechaza(nivel, '{"id_cliente": "2"}'), \
        "TODO [1]: \"2\" (texto) no debe aceptarse: usa StrictInt"


def test_todo_1_rechaza_cero_y_negativos(nivel):
    tiene_campo(nivel)
    assert rechaza(nivel, '{"id_cliente": 0}'), "TODO [1]: 0 no debe aceptarse: usa Field(gt=0)"
    assert rechaza(nivel, '{"id_cliente": -5}'), "TODO [1]: -5 no debe aceptarse: usa Field(gt=0)"


def test_todo_1_rechaza_campos_extra(nivel):
    tiene_campo(nivel)
    assert rechaza(nivel, '{"id_cliente": 2, "nombre": "Ana"}'), \
        "TODO [1]: los campos extra deben rechazarse: model_config = {\"extra\": \"forbid\"}"


def test_todo_1_campo_obligatorio(nivel):
    tiene_campo(nivel)
    assert rechaza(nivel, "{}"), \
        "TODO [1]: id_cliente no debe tener valor por defecto (usa Field(gt=0), sin default)"


# --- TODO [2]: el error de validación como texto para el modelo ---------------

def error_de(nivel, texto_json):
    try:
        nivel.ExtraccionCliente.model_validate_json(texto_json)
    except ValidationError as error:
        return error
    pytest.skip("hace falta el TODO [1] para generar el error")


def test_todo_2_una_linea_por_error(nivel):
    error = error_de(nivel, '{"id_cliente": "dos"}')
    texto = nivel.describir_errores(error)
    assert isinstance(texto, str), "TODO [2]: describir_errores debe devolver un texto"
    assert texto.startswith("- id_cliente: "), \
        "TODO [2]: cada línea debe ser '- <campo>: <mensaje>'"
    assert "https://" not in texto, "TODO [2]: usa error.errors(include_url=False)"


def test_todo_2_varios_errores(nivel):
    error = error_de(nivel, '{"id_cliente": -1, "nombre": "Ana"}')
    lineas = nivel.describir_errores(error).split("\n")
    assert len(lineas) == 2, "TODO [2]: una línea por error, unidas con \"\\n\""
    assert any(l.startswith("- nombre: ") for l in lineas)


def test_todo_2_error_sin_campo(nivel):
    # Un texto que ni siquiera es JSON da un error sin campo (loc vacío)
    error = error_de(nivel, "Hola, el cliente es el 2")
    assert nivel.describir_errores(error).startswith("- respuesta: "), \
        "TODO [2]: si e[\"loc\"] está vacío, usa \"respuesta\" como nombre del campo"


# --- TODO [3]: la autocorrección dentro del bucle -----------------------------

def test_todo_3_primer_intento_valido(nivel, cliente_falso):
    falso = cliente_falso(nivel, '{"id_cliente": 2}')
    extraccion = nivel.extraer_cliente("¿Quién es el cliente 2?")
    assert extraccion is not None and extraccion.id_cliente == 2, \
        "TODO [3]: si la respuesta cumple el contrato, devuélvela (return)"
    assert len(falso.llamadas) == 1, "TODO [3]: con una respuesta válida no hay que reintentar"


def test_todo_3_reintenta_con_el_error(nivel, cliente_falso):
    falso = cliente_falso(nivel, ['El cliente es el 2', '{"id_cliente": 2}'])
    extraccion = nivel.extraer_cliente("¿Quién es el cliente 2?")
    assert len(falso.llamadas) == 2, "TODO [3]: tras una respuesta inválida hay que reintentar"
    assert extraccion is not None and extraccion.id_cliente == 2

    mensajes = falso.llamadas[1]["messages"]
    assert len(mensajes) == 4, \
        "TODO [3]: en el 2.º intento se envían 4 mensajes (system, user, assistant, user)"
    assert mensajes[2] == {"role": "assistant", "content": "El cliente es el 2"}, \
        "TODO [3]: añade la respuesta incorrecta con el rol assistant"
    assert mensajes[3]["role"] == "user", "TODO [3]: el error va en un mensaje con rol user"
    assert "- respuesta: " in mensajes[3]["content"], \
        "TODO [3]: el mensaje de corrección debe incluir el texto de describir_errores(error)"


def test_todo_3_se_rinde_tras_max_intentos(nivel, cliente_falso):
    falso = cliente_falso(nivel, '{"id_cliente": "2"}')   # siempre inválida
    assert nivel.extraer_cliente("¿Quién es el cliente 2?") is None
    assert len(falso.llamadas) == nivel.MAX_INTENTOS, \
        f"TODO [3]: debe intentarlo exactamente {nivel.MAX_INTENTOS} veces"
    assert len(falso.llamadas[-1]["messages"]) == 2 + 2 * (nivel.MAX_INTENTOS - 1), \
        "TODO [3]: cada intento fallido añade 2 mensajes al historial"


def test_main_tras_un_reintento(nivel, cliente_falso, entrada_usuario, capsys):
    cliente_falso(nivel, ['{"id_cliente": 0}', '{"id_cliente": 3}'])
    entrada_usuario("¿Quién es el cliente 3?")
    nivel.main()
    assert "Pedro López" in capsys.readouterr().out


# --- Con el modelo real (se salta si LM Studio no está encendido) ------------

@pytest.mark.llm
def test_con_el_modelo_real_con_numero(nivel, servidor):
    extraccion = nivel.extraer_cliente("Dame los datos del cliente número 3")
    assert extraccion is not None and extraccion.id_cliente == 3


@pytest.mark.llm
def test_con_el_modelo_real_sin_numero(nivel, servidor):
    extraccion = nivel.extraer_cliente("Buenos días")
    assert extraccion is not None and extraccion.id_cliente is None
