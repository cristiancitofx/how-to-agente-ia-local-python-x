# Verificación del Nivel 4: varias herramientas (unión discriminada y registro).
#   pytest tests/test_nivel_04.py -v

import pytest
from pydantic import ValidationError


@pytest.fixture(scope="module")
def nivel(cargar):
    return cargar("04_varias_herramientas.py")


def rechaza(contrato, datos):
    try:
        contrato.model_validate(datos)
    except ValidationError:
        return True
    return False


# --- TODO [1]: las opciones de la decisión ------------------------------------

@pytest.mark.parametrize("clase, nombre", [
    ("UsarBuscarPedidos", "buscar_pedidos"),
    ("UsarSaldoCliente", "saldo_cliente"),
    ("SinHerramienta", "ninguna"),
])
def test_todo_1_campo_herramienta(nivel, clase, nombre):
    contrato = getattr(nivel, clase)
    assert "herramienta" in contrato.model_fields, \
        f'TODO [1]: {clase} necesita el campo herramienta: Literal["{nombre}"]'
    datos = {"herramienta": nombre}
    if nombre != "ninguna":
        datos["id_cliente"] = 1
    assert contrato.model_validate(datos).herramienta == nombre
    assert rechaza(contrato, {**datos, "herramienta": "otra"}), \
        f'TODO [1]: en {clase}, herramienta solo admite "{nombre}" (usa Literal)'


def test_todo_1_heredan_el_contrato_de_su_herramienta(nivel):
    assert issubclass(nivel.UsarBuscarPedidos, nivel.BuscarPedidosInput), \
        "TODO [1]: UsarBuscarPedidos debe heredar de BuscarPedidosInput"
    assert issubclass(nivel.UsarSaldoCliente, nivel.SaldoClienteInput), \
        "TODO [1]: UsarSaldoCliente debe heredar de SaldoClienteInput"


def test_todo_1_sin_herramienta_rechaza_campos_extra(nivel):
    assert rechaza(nivel.SinHerramienta, {"herramienta": "ninguna", "id_cliente": 1}), \
        'TODO [1]: SinHerramienta debe rechazar campos extra: model_config = {"extra": "forbid"}'


# --- TODO [2]: la unión discriminada ------------------------------------------

def validador(nivel):
    assert nivel.validador_decision is not None and hasattr(nivel.validador_decision, "validate_json"), \
        "TODO [2]: validador_decision debe ser TypeAdapter(Decision)"
    return nivel.validador_decision


@pytest.mark.parametrize("texto, clase", [
    ('{"herramienta": "buscar_cliente", "id_cliente": 2}', "UsarBuscarCliente"),
    ('{"herramienta": "buscar_pedidos", "id_cliente": 1, "estado": "pendiente"}', "UsarBuscarPedidos"),
    ('{"herramienta": "saldo_cliente", "id_cliente": 3}', "UsarSaldoCliente"),
    ('{"herramienta": "ninguna"}', "SinHerramienta"),
])
def test_todo_2_elige_el_contrato_correcto(nivel, texto, clase):
    decision = validador(nivel).validate_json(texto)
    assert type(decision).__name__ == clase, \
        f"TODO [2]: este JSON debe validarse como {clase}; ¿están las 4 clases en la unión?"


def test_todo_2_valida_con_el_contrato_de_la_opcion(nivel):
    # El estado "cancelado" no existe en BuscarPedidosInput: debe rechazarse
    with pytest.raises(ValidationError):
        validador(nivel).validate_json(
            '{"herramienta": "buscar_pedidos", "id_cliente": 1, "estado": "cancelado"}')


def test_todo_2_usa_el_discriminador(nivel):
    # Con discriminator, un nombre de herramienta desconocido da UN solo error
    # de tipo "union_tag_invalid" (sin él, Pydantic prueba las 4 opciones y da 4+)
    try:
        validador(nivel).validate_json('{"herramienta": "borrar_cliente", "id_cliente": 1}')
    except ValidationError as error:
        errores = error.errors()
        assert len(errores) == 1 and errores[0]["type"] == "union_tag_invalid", \
            'TODO [2]: añade Field(discriminator="herramienta") a la unión'
    else:
        pytest.fail("TODO [2]: una herramienta desconocida debe rechazarse")


# --- TODO [3]: el registro de herramientas ------------------------------------

def test_todo_3_registro(nivel):
    esperado = {
        "buscar_cliente": (nivel.buscar_cliente, nivel.BuscarClienteInput),
        "buscar_pedidos": (nivel.buscar_pedidos, nivel.BuscarPedidosInput),
        "saldo_cliente": (nivel.saldo_cliente, nivel.SaldoClienteInput),
    }
    for nombre, valor in esperado.items():
        assert nombre in nivel.HERRAMIENTAS, f'TODO [3]: falta "{nombre}" en HERRAMIENTAS'
        assert nivel.HERRAMIENTAS[nombre] == valor, \
            f'TODO [3]: HERRAMIENTAS["{nombre}"] debe ser la tupla (función, contrato de entrada)'
    assert "ninguna" not in nivel.HERRAMIENTAS, 'TODO [3]: "ninguna" no va en el registro'


# --- TODO [4]: ejecutar la herramienta elegida --------------------------------

@pytest.mark.parametrize("respuesta, esperado", [
    ('{"herramienta": "buscar_cliente", "id_cliente": 2}', "Ana García"),
    ('{"herramienta": "buscar_pedidos", "id_cliente": 3, "estado": "pendiente"}', "Pedido 105: Webcam (pendiente)"),
    ('{"herramienta": "saldo_cliente", "id_cliente": 3}', "Saldo pendiente: $320.50"),
])
def test_todo_4_ejecuta_la_herramienta(nivel, cliente_falso, entrada_usuario, capsys, respuesta, esperado):
    cliente_falso(nivel, respuesta)
    entrada_usuario("una pregunta")
    nivel.main()
    salida = capsys.readouterr().out
    assert esperado in salida, "TODO [4]: llama a la función del registro con la entrada"
    assert "Herramienta: " in salida and "Entrada: " in salida, \
        "TODO [4]: muestra la herramienta y la entrada antes del resultado"


def test_main_sin_herramienta(nivel, cliente_falso, entrada_usuario, capsys):
    cliente_falso(nivel, '{"herramienta": "ninguna"}')
    entrada_usuario("Buenos días")
    nivel.main()
    assert "No tengo una herramienta" in capsys.readouterr().out


def test_main_reintenta_si_el_estado_no_existe(nivel, cliente_falso, entrada_usuario, capsys):
    falso = cliente_falso(nivel, [
        '{"herramienta": "buscar_pedidos", "id_cliente": 1, "estado": "cancelado"}',
        '{"herramienta": "ninguna"}',
    ])
    entrada_usuario("Pedidos cancelados del cliente 1")
    nivel.main()
    assert len(falso.llamadas) == 2
    assert "No tengo una herramienta" in capsys.readouterr().out


# --- Con el modelo real (se salta si LM Studio no está encendido) ------------

@pytest.mark.llm
@pytest.mark.parametrize("pregunta, herramienta", [
    ("¿Quién es el cliente 2?", "buscar_cliente"),
    ("¿Qué pedidos pendientes tiene el cliente 3?", "buscar_pedidos"),
    ("¿Cuánto debe el cliente 1?", "saldo_cliente"),
    ("Buenos días", "ninguna"),
])
def test_con_el_modelo_real(nivel, servidor, pregunta, herramienta):
    decision = nivel.elegir_herramienta(pregunta)
    assert decision is not None and decision.herramienta == herramienta
