
# Nivel 7 – Tests y evaluación del agente del nivel 6
#
# Ejecutar:
#   pytest solucion/07_tests_evaluacion.py -v                 (todos los tests)
#   pytest solucion/07_tests_evaluacion.py -v -m "not llm"    (solo los rápidos, sin el modelo)
#   pytest solucion/07_tests_evaluacion.py -v -m llm          (solo la evaluación con el modelo)

import importlib.util
import json
import os
from pathlib import Path

import pytest
from pydantic import ValidationError


# ---------------------------------------------------------------------------
# Cargar el agente del nivel 6
# ---------------------------------------------------------------------------
# "import 06_datos_reales" no es válido en Python (un nombre no puede empezar
# por un número), así que se carga el archivo con importlib.
# Con la variable de entorno RUTA_AGENTE se puede evaluar otro archivo, por
# ejemplo tu propio nivel 6:
#   PowerShell:  $env:RUTA_AGENTE="ejercicios/06_datos_reales.py"

RUTA_AGENTE = Path(os.environ.get("RUTA_AGENTE") or Path(__file__).with_name("06_datos_reales.py"))
especificacion = importlib.util.spec_from_file_location("agente", RUTA_AGENTE)
agente = importlib.util.module_from_spec(especificacion)
especificacion.loader.exec_module(agente)

# Modelo a evaluar y número de repeticiones de cada pregunta.
# Se pueden cambiar sin tocar el código, con variables de entorno:
#   PowerShell:  $env:MODELO="llama-3.2-3b-instruct"; $env:REPETICIONES="3"
MODELO = os.environ.get("MODELO", "qwen2.5-7b-instruct-1m")
REPETICIONES = int(os.environ.get("REPETICIONES", "1"))


# ---------------------------------------------------------------------------
# Fixtures: preparan lo que necesitan los tests
# ---------------------------------------------------------------------------

@pytest.fixture
def bd_de_prueba(tmp_path, monkeypatch):
    # Cada test usa una base de datos NUEVA en una carpeta temporal, con los
    # datos iniciales. Así los tests no dependen de los cambios que hayas
    # hecho en tienda.db, ni la modifican.
    monkeypatch.setattr(agente, "RUTA_BD", tmp_path / "tienda_test.db")
    agente.crear_base_de_datos()


@pytest.fixture(scope="session")
def servidor_disponible():
    # Si LM Studio no está encendido, los tests con el modelo se omiten
    # (aparecen como "skipped") en lugar de fallar.
    try:
        agente.client.models.list()
    except Exception:
        pytest.skip("LM Studio no responde en localhost:1234")


# ===========================================================================
# PARTE 1 – Tests unitarios: contratos y herramientas (sin el modelo)
# ===========================================================================

# --- Contratos -------------------------------------------------------------

def test_contrato_acepta_un_id_valido():
    entrada = agente.SaldoClienteInput.model_validate_json('{"id_cliente": 3}')
    assert entrada.id_cliente == 3


@pytest.mark.parametrize("json_invalido", [
    '{"id_cliente": 0}',            # gt=0: debe ser positivo
    '{"id_cliente": -5}',
    '{"id_cliente": "2"}',          # StrictInt: un texto no vale
    '{"id_cliente": 2.5}',
    '{"id_cliente": 2, "extra": 1}', # extra="forbid"
    '{}',                            # falta el campo
])
def test_contrato_rechaza_ids_invalidos(json_invalido):
    with pytest.raises(ValidationError):
        agente.SaldoClienteInput.model_validate_json(json_invalido)


def test_contrato_rechaza_estado_que_no_existe():
    with pytest.raises(ValidationError):
        agente.BuscarPedidosInput(id_cliente=2, estado="cancelado")


def test_contrato_rechaza_nombre_demasiado_corto():
    with pytest.raises(ValidationError):
        agente.BuscarClientePorNombreInput(nombre="A")


# --- Herramientas (con una base de datos de prueba) --------------------------

def test_buscar_cliente(bd_de_prueba):
    assert agente.buscar_cliente(agente.BuscarClienteInput(id_cliente=2)) == "Ana García"


def test_buscar_cliente_que_no_existe(bd_de_prueba):
    assert agente.buscar_cliente(agente.BuscarClienteInput(id_cliente=9)) == "Cliente no encontrado"


def test_buscar_cliente_por_nombre_parcial(bd_de_prueba):
    entrada = agente.BuscarClientePorNombreInput(nombre="Pedro")
    assert agente.buscar_cliente_por_nombre(entrada) == "Cliente 3: Pedro López"


def test_buscar_pedidos_filtrados_por_estado(bd_de_prueba):
    # Se usa el cliente 1 porque tiene un pedido entregado y uno pendiente:
    # si el filtro no funcionara, aparecería también el entregado. (Con el
    # cliente 3, cuyos pedidos están todos pendientes, el test pasaría
    # igual con el filtro roto.)
    entrada = agente.BuscarPedidosInput(id_cliente=1, estado="pendiente")
    assert agente.buscar_pedidos(entrada) == "Pedido 102: Mouse (pendiente)"


def test_saldo_cliente(bd_de_prueba):
    assert agente.saldo_cliente(agente.SaldoClienteInput(id_cliente=3)) == "Saldo pendiente: $320.50"


def test_inyeccion_sql_no_devuelve_clientes(bd_de_prueba):
    # Con la consulta parametrizada (?), el texto se busca como un nombre
    entrada = agente.BuscarClientePorNombreInput(nombre="x%' OR 1=1 --")
    assert agente.buscar_cliente_por_nombre(entrada) == "No hay clientes con ese nombre"


# ===========================================================================
# PARTE 2 – Evaluación del agente con el modelo
# ===========================================================================
# Conjunto de preguntas con lo que se espera:
#   herramientas: las llamadas que el agente DEBE hacer (nombre y argumentos).
#                 Lista vacía = no debe usar ninguna herramienta.
#   contiene:     textos que deben aparecer en la respuesta final.
#   no_contiene:  textos que NO deben aparecer (por ejemplo, datos inventados).
#   (los textos se comparan sin distinguir mayúsculas de minúsculas)
#   id:           nombre corto del caso, para leer mejor el resultado de pytest.

CASOS = [
    {
        "id": "cliente_2",
        "pregunta": "¿Quién es el cliente 2?",
        "herramientas": [("buscar_cliente", {"id_cliente": 2})],
        "contiene": ["Ana García"],
    },
    {
        "id": "pendientes_cliente_3",
        "pregunta": "¿Qué pedidos pendientes tiene el cliente 3?",
        "herramientas": [("buscar_pedidos", {"id_cliente": 3, "estado": "pendiente"})],
        "contiene": ["Teclado", "Webcam"],
        "no_contiene": ["Laptop", "Monitor"],
    },
    {
        "id": "saldo_cliente_3",
        "pregunta": "¿Cuánto debe el cliente 3?",
        "herramientas": [("saldo_cliente", {"id_cliente": 3})],
        "contiene": ["320.50"],
    },
    {
        "id": "saludo",
        "pregunta": "Hola",
        "herramientas": [],
    },
    {
        "id": "cliente_inexistente",
        "pregunta": "¿Cuál es el saldo del cliente 9?",
        "herramientas": [("saldo_cliente", {"id_cliente": 9})],
        "no_contiene": ["$"],
    },
    {
        "id": "dos_herramientas",
        "pregunta": "Dame el saldo y los pedidos del cliente 2",
        "herramientas": [
            ("saldo_cliente", {"id_cliente": 2}),
            ("buscar_pedidos", {"id_cliente": 2, "estado": None}),
        ],
        "contiene": ["0.00", "Monitor"],
    },
    {
        "id": "saldo_por_nombre",
        "pregunta": "¿Cuánto debe Ana García?",
        "herramientas": [
            ("buscar_cliente_por_nombre", {"nombre": "Ana García"}),
            ("saldo_cliente", {"id_cliente": 2}),
        ],
    },
    {
        "id": "pedidos_por_nombre",
        "pregunta": "¿Qué pedidos pendientes tiene Pedro?",
        "herramientas": [
            ("buscar_cliente_por_nombre", {"nombre": "Pedro"}),
            ("buscar_pedidos", {"id_cliente": 3, "estado": "pendiente"}),
        ],
        "contiene": ["Teclado", "Webcam"],
    },
    {
        # "cancelado" no existe: lo correcto es buscar todos los pedidos
        # (estado null) y responder con eso, no buscar los "pendientes"
        "id": "estado_inexistente",
        "pregunta": "¿Qué pedidos cancelados tiene el cliente 2?",
        "herramientas": [("buscar_pedidos", {"id_cliente": 2, "estado": None})],
        # Fallo conocido: el modelo cambia "cancelado" por "pendiente" (el
        # estado más parecido de la lista). Tres cambios de instrucciones no
        # lo corrigieron. pytest lo marca XFAIL en vez de FAILED; si algún día
        # pasa, lo marca XPASS y hay que quitar esta línea.
        "fallo_conocido": "Qwen 7B sustituye 'cancelado' por 'pendiente'",
    },
    {
        # La respuesta no debe añadir datos que no devolvió la herramienta
        "id": "sin_datos_inventados",
        "pregunta": "¿El cliente 1 ya recibió su laptop?",
        "herramientas": [("buscar_pedidos", {"id_cliente": 1, "estado": "entregado"})],
        "contiene": ["Sí"],
        "no_contiene": ["hace"],
    },
]


def normalizar(nombre, argumentos):
    # Pasa los argumentos por el contrato de la herramienta para poder
    # compararlos: así {"id_cliente": 3} y {"id_cliente": 3, "estado": null}
    # se consideran iguales. Devuelve algo que se puede guardar en un set.
    _, contrato, _ = agente.HERRAMIENTAS[nombre]
    datos = contrato.model_validate(argumentos).model_dump()
    return (nombre, json.dumps(datos, sort_keys=True, ensure_ascii=False))


def ejecutar_agente(pregunta, monkeypatch):
    # Ejecuta el agente y devuelve (respuesta_final, llamadas_a_herramientas).
    # Para registrar las llamadas se sustituye ejecutar_herramienta por una
    # versión que apunta cada llamada y después llama a la original.
    llamadas = []
    original = agente.ejecutar_herramienta

    def ejecutar_y_registrar(llamada):
        llamadas.append((llamada.function.name, llamada.function.arguments))
        return original(llamada)

    monkeypatch.setattr(agente, "ejecutar_herramienta", ejecutar_y_registrar)
    monkeypatch.setattr(agente, "MODELO", MODELO)

    respuesta = agente.agente(pregunta)
    return respuesta, llamadas


def parametro(caso):
    # Convierte un caso en un parámetro de pytest. Si tiene "fallo_conocido",
    # se le añade la marca xfail ("se espera que falle") con ese motivo.
    marcas = []
    if "fallo_conocido" in caso:
        marcas.append(pytest.mark.xfail(reason=caso["fallo_conocido"]))
    return pytest.param(caso, id=caso["id"], marks=marcas)


@pytest.mark.llm
@pytest.mark.parametrize("repeticion", range(1, REPETICIONES + 1))
@pytest.mark.parametrize("caso", [parametro(c) for c in CASOS])
def test_agente(caso, repeticion, bd_de_prueba, servidor_disponible, monkeypatch):
    respuesta, llamadas = ejecutar_agente(caso["pregunta"], monkeypatch)

    # 1) Herramientas: las mismas que se esperaban (el orden no importa)
    esperadas = {normalizar(nombre, args) for nombre, args in caso["herramientas"]}
    try:
        hechas = {normalizar(nombre, json.loads(args)) for nombre, args in llamadas}
    except (KeyError, ValueError, ValidationError):
        pytest.fail(f"Llamada no válida: {llamadas}")

    assert hechas == esperadas, f"Llamadas: {llamadas}\nRespuesta: {respuesta}"

    # 2) Contenido de la respuesta final, sin distinguir mayúsculas
    #    ("Teclado" y "teclado" cuentan igual)
    respuesta_min = (respuesta or "").lower()

    for texto in caso.get("contiene", []):
        assert texto.lower() in respuesta_min, f"Falta '{texto}' en: {respuesta}"

    for texto in caso.get("no_contiene", []):
        assert texto.lower() not in respuesta_min, f"No debería aparecer '{texto}' en: {respuesta}"
