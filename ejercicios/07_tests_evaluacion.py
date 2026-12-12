# =============================================================================
# EJERCICIO – Nivel 7: tests y evaluación del agente
#
# Objetivo:  esta vez TÚ escribes los tests. Primero tests unitarios de los
#            contratos y las herramientas (rápidos, sin el modelo); después
#            un conjunto de preguntas para evaluar al agente con el modelo.
# Enunciado: How-To-Guia-Agente-LLM-Local.md → Parte 3 → Nivel 7 → Ejercicio del nivel 7
#
# Se prueba el agente de solucion/06_datos_reales.py (así no dependes de tu
# nivel 6). Para probar el tuyo:  $env:RUTA_AGENTE="ejercicios/06_datos_reales.py"
#
# Completa los TODO [1] a [5] y después:
#   Ejecuta tus tests:  pytest ejercicios/07_tests_evaluacion.py -v -m "not llm"
#                       pytest ejercicios/07_tests_evaluacion.py -v -m llm   (con LM Studio)
#   Comprueba:          pytest tests/test_nivel_07.py -v
#   Compara:            solucion/07_tests_evaluacion.py
#
# ¿Cómo se comprueba que tus tests sirven? tests/test_nivel_07.py ejecuta tus
# tests contra el agente correcto (deben pasar) y contra copias del agente con
# un error puesto a propósito (al menos uno de tus tests debe fallar). Un test
# que nunca falla no protege de nada.
# =============================================================================

import importlib.util
import json
import os
from pathlib import Path

import pytest
from pydantic import ValidationError


# ---------------------------------------------------------------------------
# Cargar el agente del nivel 6 (ya resuelto)
# ---------------------------------------------------------------------------
# "import 06_datos_reales" no es válido en Python (un nombre no puede empezar
# por un número), así que se carga el archivo con importlib.

RAIZ = Path(__file__).resolve().parent.parent
RUTA_AGENTE = Path(os.environ.get("RUTA_AGENTE") or RAIZ / "solucion" / "06_datos_reales.py")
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
    # TODO [1] Cada test debe usar una base de datos NUEVA, con los datos
    #   iniciales, en una carpeta temporal (tmp_path, la da pytest):
    #   1. Cambia agente.RUTA_BD por tmp_path / "tienda_test.db".
    #      Pista: monkeypatch.setattr(agente, "RUTA_BD", ...)
    #      (monkeypatch deshace el cambio al terminar cada test)
    #   2. Llama a agente.crear_base_de_datos()
    #   Así los tests no dependen de tu tienda.db, ni la modifican.
    raise NotImplementedError("Completa el TODO [1]")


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


# TODO [2] Escribe los JSON que el contrato SaldoClienteInput debe RECHAZAR.
#   Uno por cada regla del contrato (repasa IdCliente en el nivel 6):
#     - gt=0                → un 0, y un número negativo
#     - StrictInt           → el número escrito como texto ("2") y un decimal
#     - extra="forbid"      → un campo que no existe en el contrato
#     - campo obligatorio   → un JSON sin id_cliente
#   Ejemplo de elemento:  '{"id_cliente": 0}',
@pytest.mark.parametrize("json_invalido", [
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
# Dos ejemplos ya escritos. Fíjate: piden la fixture bd_de_prueba como
# argumento, y comparan el resultado EXACTO de la herramienta.

def test_buscar_cliente(bd_de_prueba):
    assert agente.buscar_cliente(agente.BuscarClienteInput(id_cliente=2)) == "Ana García"


def test_buscar_cliente_que_no_existe(bd_de_prueba):
    assert agente.buscar_cliente(agente.BuscarClienteInput(id_cliente=9)) == "Cliente no encontrado"


# TODO [3] Escribe estos cuatro tests, siguiendo los ejemplos de arriba.
#   Los datos iniciales están en CLIENTES_INICIALES y PEDIDOS_INICIALES
#   del nivel 6.
#
#   a) test_buscar_cliente_por_nombre_parcial
#      buscar_cliente_por_nombre con nombre="Pedro" → "Cliente 3: Pedro López"
#
#   b) test_buscar_pedidos_filtrados_por_estado
#      buscar_pedidos con estado="pendiente" debe devolver SOLO los pendientes.
#      Elige bien el cliente: necesitas uno que tenga pedidos pendientes Y de
#      otro estado. Si todos sus pedidos están pendientes (como el cliente 3),
#      el test pasaría igual aunque el filtro no funcionara.
#
#   c) test_saldo_cliente
#      saldo_cliente del cliente 3 → "Saldo pendiente: $320.50"
#
#   d) test_inyeccion_sql_no_devuelve_clientes
#      Busca por el nombre  "x%' OR 1=1 --"  y comprueba que la respuesta es
#      "No hay clientes con ese nombre". Si el nombre se metiera dentro del
#      SQL (en vez de usar ?), esa búsqueda devolvería TODOS los clientes.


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
        "id": "cliente_inexistente",
        "pregunta": "¿Cuál es el saldo del cliente 9?",
        "herramientas": [("saldo_cliente", {"id_cliente": 9})],
        "no_contiene": ["$"],
    },
    {
        # "cancelado" no existe: lo correcto es buscar todos los pedidos
        # (estado null) y responder con eso, no buscar los "pendientes"
        "id": "estado_inexistente",
        "pregunta": "¿Qué pedidos cancelados tiene el cliente 2?",
        "herramientas": [("buscar_pedidos", {"id_cliente": 2, "estado": None})],
        # Fallo conocido: pytest lo marca XFAIL en vez de FAILED; si algún día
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

    # TODO [4] Añade tres casos más, con el mismo formato:
    #   a) "saludo": una pregunta que NO necesita herramientas (por ejemplo
    #      "Hola"). herramientas: [] (lista vacía).
    #   b) "dos_herramientas": una pregunta que necesite DOS herramientas a la
    #      vez, p. ej. "Dame el saldo y los pedidos del cliente 2"
    #      → saldo_cliente y buscar_pedidos (con "estado": None = todos).
    #   c) "pedidos_por_nombre": una pregunta con el NOMBRE del cliente en vez
    #      de su número, p. ej. "¿Qué pedidos pendientes tiene Pedro?"
    #      → primero buscar_cliente_por_nombre y después buscar_pedidos.
    #   Los argumentos deben cumplir el contrato de cada herramienta.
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
    # llamadas_a_herramientas es una lista de (nombre, argumentos en texto JSON),
    # por ejemplo [("saldo_cliente", '{"id_cliente": 3}')].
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

    # TODO [5] Compara lo que hizo el agente con lo que espera el caso:
    #   1) Herramientas: las mismas que caso["herramientas"], sin importar el orden.
    #      - esperadas: un set con normalizar(nombre, args) de cada caso["herramientas"]
    #      - hechas: un set con normalizar(nombre, json.loads(args)) de cada llamada
    #        (los argumentos del modelo llegan como texto JSON: por eso json.loads).
    #        Si el modelo pidió algo inválido, normalizar lanza KeyError
    #        (herramienta que no existe), ValueError (JSON roto) o
    #        ValidationError: captúralos y usa pytest.fail(f"Llamada no válida: {llamadas}")
    #      - assert hechas == esperadas, con un mensaje que muestre llamadas y respuesta
    #   2) Respuesta: sin distinguir mayúsculas (.lower() en los dos lados)
    #      - cada texto de caso.get("contiene", []) debe aparecer en la respuesta
    #      - ningún texto de caso.get("no_contiene", []) debe aparecer
    #      Ojo: la respuesta puede ser None; usa (respuesta or "").
    raise NotImplementedError("Completa el TODO [5]")
