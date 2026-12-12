# Verificación del Nivel 7: ¿tus tests detectan errores de verdad?
#   pytest tests/test_nivel_07.py -v
#
# Tus tests unitarios (TODO [1] a [3]) se ejecutan:
#   - contra el agente correcto (solucion/06): todos deben PASAR;
#   - contra "mutantes": copias del agente con UN error puesto a propósito.
#     Contra cada mutante, al menos uno de tus tests debe FALLAR. Si todos
#     pasan, el mutante "sobrevive": tus tests no ven ese error.
# La evaluación (TODO [4] y [5]) se comprueba con un modelo falso: no hace
# falta LM Studio.

import os
import subprocess
import sys

import pytest
from pydantic import ValidationError

from conftest import RAIZ

AGENTE_CORRECTO = RAIZ / "solucion" / "06_datos_reales.py"


def ejecutar_tus_tests(carpeta, ruta_agente):
    """Ejecuta los tests unitarios de tu 07 (sin el modelo) contra ruta_agente."""
    entorno = {**os.environ, "RUTA_AGENTE": str(ruta_agente), "PYTHONUTF8": "1"}
    return subprocess.run(
        [sys.executable, "-m", "pytest", str(carpeta / "07_tests_evaluacion.py"),
         "-m", "not llm", "-q", "-p", "no:cacheprovider", "--no-header"],
        cwd=RAIZ, env=entorno, capture_output=True, text=True, encoding="utf-8",
    )


def resumen(resultado, lineas=15):
    return "\n".join(resultado.stdout.strip().splitlines()[-lineas:])


# --- TODO [1] a [3]: tus tests unitarios --------------------------------------

@pytest.fixture(scope="module")
def resultado_correcto(carpeta):
    return ejecutar_tus_tests(carpeta, AGENTE_CORRECTO)


def test_todo_1_a_3_pasan_con_el_agente_correcto(resultado_correcto):
    if resultado_correcto.returncode != 0:
        pytest.fail(
            "Tus tests deben pasar con el agente correcto (solucion/06). "
            "Si falla bd_de_prueba, revisa el TODO [1].\n" + resumen(resultado_correcto),
            pytrace=False)


# Cada mutante: (id, texto original del nivel 6, texto con el error, pista)
MUTANTES = [
    ("sin_gt_0",
     'Field(gt=0, description="Número del cliente")',
     'Field(description="Número del cliente")',
     "TODO [2]: el contrato ya no exige id_cliente > 0. Añade un caso con 0 o negativo."),
    ("sin_strictint",
     "Annotated[StrictInt,",
     "Annotated[int,",
     'TODO [2]: el contrato acepta "2" (texto) como número. Añade ese caso.'),
    ("acepta_campos_extra",
     'model_config = {"extra": "forbid"}',
     'model_config = {"extra": "ignore"}',
     "TODO [2]: el contrato acepta campos que no existen. Añade un JSON con un campo extra."),
    ("id_cliente_opcional",
     'class SaldoClienteInput(BaseModel):\n    model_config = {"extra": "forbid"}\n    id_cliente: IdCliente\n',
     'class SaldoClienteInput(BaseModel):\n    model_config = {"extra": "forbid"}\n    id_cliente: IdCliente = 1\n',
     "TODO [2]: id_cliente ya no es obligatorio. Añade un JSON sin id_cliente: '{}'."),
    ("nombre_exacto",
     '(f"%{entrada.nombre}%",)',
     "(entrada.nombre,)",
     "TODO [3a]: la búsqueda por nombre ya no encuentra partes del nombre (\"Pedro\")."),
    ("sin_filtro_estado",
     "if entrada.estado is not None:",
     "if False:",
     "TODO [3b]: buscar_pedidos ignora el estado. Comprueba que solo salen los pendientes."),
    ("saldo_mal_formateado",
     ":.2f}",
     ":.1f}",
     'TODO [3c]: el saldo sale como "$320.5". Compara el texto exacto "Saldo pendiente: $320.50".'),
    ("inyeccion_sql",
     '"SELECT id_cliente, nombre FROM clientes WHERE nombre LIKE ? ORDER BY id_cliente",\n'
     '        (f"%{entrada.nombre}%",)',
     'f"SELECT id_cliente, nombre FROM clientes WHERE nombre LIKE \'%{entrada.nombre}%\' ORDER BY id_cliente"',
     "TODO [3d]: el nombre va dentro del SQL (inyección SQL) y tus tests no lo detectan."),
]


@pytest.mark.parametrize("nombre, original, cambio, pista", MUTANTES, ids=[m[0] for m in MUTANTES])
def test_todo_2_y_3_detectan_el_error(carpeta, resultado_correcto, tmp_path,
                                      nombre, original, cambio, pista):
    if resultado_correcto.returncode != 0:
        pytest.skip("primero tus tests deben pasar con el agente correcto")
    codigo = AGENTE_CORRECTO.read_text(encoding="utf-8")
    assert original in codigo, f"(error del test: no se encontró el texto del mutante {nombre})"
    mutante = tmp_path / "06_datos_reales.py"
    mutante.write_text(codigo.replace(original, cambio), encoding="utf-8")

    if ejecutar_tus_tests(carpeta, mutante).returncode == 0:
        pytest.fail(f"El mutante '{nombre}' sobrevive. {pista}", pytrace=False)


# --- TODO [4]: los casos de la evaluación -------------------------------------

@pytest.fixture(scope="module")
def nivel(cargar):
    return cargar("07_tests_evaluacion.py")


def test_todo_4_casos(nivel):
    casos = nivel.CASOS
    ids = [c.get("id") for c in casos]
    assert len(ids) == len(set(ids)), "TODO [4]: cada caso necesita un id distinto"
    assert len(casos) >= 9, f"TODO [4]: añade los tres casos (hay {len(casos)}, deben ser 9)"

    for caso in casos:
        assert caso.get("pregunta"), f"TODO [4]: al caso {caso.get('id')} le falta la pregunta"
        for nombre, argumentos in caso.get("herramientas", []):
            try:
                nivel.normalizar(nombre, argumentos)
            except (KeyError, ValidationError) as error:
                pytest.fail(f"TODO [4]: en el caso {caso['id']}, {nombre}({argumentos}) "
                            f"no es una llamada válida: {error}")

    nombres = [{n for n, _ in c.get("herramientas", [])} for c in casos]
    assert any("herramientas" in c and c["herramientas"] == [] for c in casos), \
        "TODO [4a]: falta un caso sin herramientas (herramientas: [])"
    assert any({"saldo_cliente", "buscar_pedidos"} <= n for n in nombres), \
        "TODO [4b]: falta un caso con dos herramientas (saldo_cliente y buscar_pedidos)"
    assert any({"buscar_cliente_por_nombre", "buscar_pedidos"} <= n for n in nombres), \
        "TODO [4c]: falta un caso por nombre (buscar_cliente_por_nombre y buscar_pedidos)"


# --- TODO [5]: comparar lo que hizo el agente con lo esperado -----------------
# test_agente se llama directamente, con casos de prueba propios y un modelo
# falso que hace exactamente lo que indica cada test.

@pytest.fixture
def evaluar(nivel, tmp_path, monkeypatch, cliente_falso):
    """evaluar(caso, respuestas_del_modelo) ejecuta TU test_agente con un modelo falso."""
    monkeypatch.setattr(nivel.agente, "RUTA_BD", tmp_path / "tienda_test.db")
    nivel.agente.crear_base_de_datos()

    def _evaluar(caso, respuestas):
        cliente_falso(nivel.agente, respuestas)
        nivel.test_agente(caso, 1, None, None, monkeypatch)

    return _evaluar


FALLA = (AssertionError, pytest.fail.Exception)


def debe_fallar(evaluar, caso, respuestas, mensaje, errores=FALLA):
    """Tu test_agente debe FALLAR (assert o pytest.fail) con este comportamiento del modelo."""
    try:
        evaluar(caso, respuestas)
    except errores:
        return
    except Exception as error:
        pytest.fail(f"{mensaje} (tu test lanzó {type(error).__name__}: {error})")
    pytest.fail(mensaje)

CASO_CLIENTE_2 = {"id": "c2", "pregunta": "¿Quién es el cliente 2?",
                  "herramientas": [("buscar_cliente", {"id_cliente": 2})],
                  "contiene": ["Ana García"]}


def test_todo_5_aprueba_lo_correcto(evaluar, pide_herramientas):
    evaluar(CASO_CLIENTE_2, [pide_herramientas(("buscar_cliente", '{"id_cliente": 2}')),
                             "El cliente 2 es Ana García."])


def test_todo_5_sin_distinguir_mayusculas(evaluar, pide_herramientas):
    evaluar(CASO_CLIENTE_2, [pide_herramientas(("buscar_cliente", '{"id_cliente": 2}')),
                             "el cliente 2 es ANA GARCÍA."])


def test_todo_5_el_orden_de_las_herramientas_no_importa(evaluar, pide_herramientas):
    caso = {"id": "dos", "pregunta": "Saldo y pedidos del cliente 2",
            "herramientas": [("saldo_cliente", {"id_cliente": 2}),
                             ("buscar_pedidos", {"id_cliente": 2, "estado": None})]}
    # El modelo las pide al revés y sin "estado": debe contar como correcto
    evaluar(caso, [pide_herramientas(("buscar_pedidos", '{"id_cliente": 2}'),
                                     ("saldo_cliente", '{"id_cliente": 2}')),
                   "Debe $0.00 y tiene un Monitor enviado."])


def test_todo_5_detecta_argumentos_distintos(evaluar, pide_herramientas):
    debe_fallar(evaluar, CASO_CLIENTE_2,
                [pide_herramientas(("buscar_cliente", '{"id_cliente": 3}')), "Ana García"],
                "TODO [5]: id_cliente 3 en vez de 2 debe fallar (assert hechas == esperadas)")


def test_todo_5_detecta_herramientas_de_mas(evaluar, pide_herramientas):
    caso = {"id": "hola", "pregunta": "Hola", "herramientas": []}
    debe_fallar(evaluar, caso, [pide_herramientas(("buscar_cliente", '{"id_cliente": 1}')), "Hola"],
                "TODO [5]: usar una herramienta cuando se esperaban [] debe fallar")


def test_todo_5_detecta_llamada_no_valida(evaluar, pide_herramientas):
    debe_fallar(evaluar, CASO_CLIENTE_2,
                [pide_herramientas(("borrar_cliente", '{"id_cliente": 2}')), "Ana García"],
                "TODO [5]: una herramienta que no existe debe dar pytest.fail(...)",
                errores=pytest.fail.Exception)


def test_todo_5_detecta_texto_que_falta(evaluar, pide_herramientas):
    debe_fallar(evaluar, CASO_CLIENTE_2,
                [pide_herramientas(("buscar_cliente", '{"id_cliente": 2}')), "No lo sé."],
                'TODO [5]: si falta un texto de "contiene", debe fallar')


def test_todo_5_detecta_texto_prohibido(evaluar, pide_herramientas):
    caso = {**CASO_CLIENTE_2, "no_contiene": ["Pérez"]}
    debe_fallar(evaluar, caso,
                [pide_herramientas(("buscar_cliente", '{"id_cliente": 2}')),
                 "Es Ana García (antes, Juan Pérez)."],
                'TODO [5]: si aparece un texto de "no_contiene", debe fallar')


def test_todo_5_respuesta_vacia(evaluar):
    caso = {"id": "hola", "pregunta": "Hola", "herramientas": []}
    evaluar(caso, [None])   # sin "contiene": una respuesta None no debe romper el test
