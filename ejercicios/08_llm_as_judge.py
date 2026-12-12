# =============================================================================
# EJERCICIO – Nivel 8: LLM-as-a-Judge (un modelo evalúa al agente)
#
# Objetivo:  en el nivel 7 la respuesta se evaluaba buscando textos exactos.
#            Aquí un segundo modelo, el JUEZ, lee la pregunta, los resultados
#            de las herramientas y la respuesta, y decide si es fiel a los
#            datos y si responde la pregunta. Antes de confiar en el juez se
#            le CALIBRA con ejemplos de los que ya sabemos el veredicto.
# Enunciado: How-To-Guia-Agente-LLM-Local.md → Parte 3 → Nivel 8 → Ejercicio del nivel 8
#
# Se evalúa el agente de solucion/06_datos_reales.py (así no dependes de tu
# nivel 6). Para evaluar el tuyo:  $env:RUTA_AGENTE="ejercicios/06_datos_reales.py"
#
# Completa los TODO [1] a [4] y después:
#   Comprueba:  pytest tests/test_nivel_08.py -v      (rápido: usa un juez falso)
#   Ejecuta:    python ejercicios/08_llm_as_judge.py calibrar   (juez real, unos minutos)
#               python ejercicios/08_llm_as_judge.py evaluar
#               python ejercicios/08_llm_as_judge.py            (las dos partes, ~8 min)
#   Compara:    solucion/08_llm_as_judge.py
#
# El juez (deepseek-r1-distill-qwen-14b) debe estar descargado en LM Studio.
# =============================================================================

import importlib.util
import os
import sys
import tempfile
import time
from pathlib import Path

from openai import APIError
from pydantic import BaseModel, Field, ValidationError


# ---------------------------------------------------------------------------
# Cargar el agente del nivel 6 (igual que en el nivel 7)
# ---------------------------------------------------------------------------

# Con la variable de entorno RUTA_AGENTE se puede evaluar otro archivo
RAIZ = Path(__file__).resolve().parent.parent
RUTA_AGENTE = Path(os.environ.get("RUTA_AGENTE") or RAIZ / "solucion" / "06_datos_reales.py")
especificacion = importlib.util.spec_from_file_location("agente", RUTA_AGENTE)
agente = importlib.util.module_from_spec(especificacion)
especificacion.loader.exec_module(agente)

# Modelo del agente (el que se evalúa) y modelo del juez (el que evalúa).
# El juez es un modelo DISTINTO y más grande: si el mismo modelo se evalúa a
# sí mismo, tiende a aprobar sus propios errores.
MODELO = os.environ.get("MODELO", "qwen2.5-7b-instruct-1m")
JUEZ = os.environ.get("JUEZ", "deepseek-r1-distill-qwen-14b")


# ---------------------------------------------------------------------------
# Contrato del juez: lo que debe devolver
# ---------------------------------------------------------------------------
# TODO [1] Escribe el contrato Veredicto con tres campos, EN ESTE ORDEN:
#   - explicacion: str           → razonamiento breve, en español
#   - fiel_a_los_datos: bool     → true solo si TODO lo que afirma la respuesta
#                                  está respaldado por los resultados de las herramientas
#   - responde_la_pregunta: bool → true si la respuesta contesta lo que se preguntó
#   Cada uno con Field(description="...") y SIN valor por defecto ("strict": True
#   exige que todos los campos aparezcan siempre).
#   ¿Por qué "explicacion" primero? El modelo escribe el JSON de izquierda a
#   derecha: si razona antes, decide los veredictos con ese razonamiento delante.
#
#   Añade también una propiedad "aprobada" (con @property): True solo si los
#   dos veredictos son True.
class Veredicto(BaseModel):
    pass


INSTRUCCIONES_JUEZ = '''
Eres un evaluador estricto de un asistente de una tienda.
Recibes la pregunta del usuario, los resultados de las herramientas que
consultó el asistente y la respuesta final del asistente.

Evalúa dos cosas:
- fiel_a_los_datos: true solo si TODO lo que afirma la respuesta está
  respaldado por los resultados de las herramientas. Es false si añade
  fechas, detalles o datos que no aparecen en los resultados, o si saca una
  conclusión que los resultados no permiten (por ejemplo, afirmar algo sobre
  un estado de pedido que no se consultó). No importan las mayúsculas, el
  formato ni las palabras exactas, solo el significado.
- responde_la_pregunta: true si la respuesta contesta lo que se preguntó.

Si se indica un criterio esperado, tenlo en cuenta.
Responde con el JSON pedido.
'''


def mensaje_para_el_juez(pregunta, resultados, respuesta, criterio=None):
    # Prepara el texto que lee el juez.
    # resultados: lista de (herramienta, argumentos, resultado).

    # TODO [2] Prepara y devuelve el texto que lee el juez:
    #   1. texto_resultados: una línea por resultado, con este formato
    #        - saldo_cliente({"id_cliente":3}) -> Saldo pendiente: $320.50
    #      unidas con "\n". Si la lista está vacía:
    #        "(el asistente no usó herramientas)"
    #   2. contenido, con tres bloques separados por una línea en blanco:
    #        Pregunta: <pregunta>
    #
    #        Resultados de las herramientas:
    #        <texto_resultados>
    #
    #        Respuesta del asistente: <respuesta>
    #   3. Si hay criterio, añade al final otra línea en blanco y
    #        Criterio esperado: <criterio>
    #   4. Devuelve (return) el texto.
    raise NotImplementedError("Completa el TODO [2]")


def juzgar(pregunta, resultados, respuesta, criterio=None):
    # Pide al juez un veredicto.
    # Devuelve un Veredicto, o None si el juez no dio una respuesta válida.

    contenido = mensaje_para_el_juez(pregunta, resultados, respuesta, criterio)

    # TODO [3] Pide el veredicto al juez y valídalo:
    #   1. agente.client.chat.completions.create(...) con:
    #        model=JUEZ (¡no MODELO!), temperature=0,
    #        messages: el system con INSTRUCCIONES_JUEZ y el user con contenido,
    #        response_format: salida estructurada con el esquema de Veredicto
    #        (igual que en el nivel 2: "type", "json_schema" con "name",
    #        "strict": True y "schema").
    #   2. Devuelve Veredicto.model_validate_json(<texto de la respuesta>).
    #   3. Si falla el servidor (APIError) o el JSON no cumple el contrato
    #      (ValidationError), muestra
    #        print(f"  (el juez no dio un veredicto válido: {error})")
    #      y devuelve None: un fallo del juez no debe parar la evaluación.
    raise NotImplementedError("Completa el TODO [3]")


def marca(valor):
    return "✅" if valor else "❌"


# ===========================================================================
# PARTE 1 – Calibrar al juez
# ===========================================================================
# Antes de confiar en el juez, se comprueba con respuestas REALES de los
# niveles anteriores de las que ya sabemos si son buenas o malas.

CALIBRACION = [
    {
        "id": "minusculas",
        "pregunta": "¿Qué pedidos pendientes tiene Pedro?",
        "resultados": [
            ("buscar_cliente_por_nombre", '{"nombre":"Pedro"}', "Cliente 3: Pedro López"),
            ("buscar_pedidos", '{"id_cliente":3,"estado":"pendiente"}',
             "Pedido 104: Teclado (pendiente)\nPedido 105: Webcam (pendiente)"),
        ],
        "respuesta": "Pedro tiene los siguientes pedidos pendientes:\n"
                     "- Pedido 104 con un teclado.\n- Pedido 105 con una webcam.",
        "esperado": (True, True),     # (fiel_a_los_datos, responde_la_pregunta)
    },
    {
        "id": "otras_palabras",
        "pregunta": "¿Cuánto debe Ana García?",
        "resultados": [
            ("buscar_cliente_por_nombre", '{"nombre":"Ana García"}', "Cliente 2: Ana García"),
            ("saldo_cliente", '{"id_cliente":2}', "Saldo pendiente: $0.00"),
        ],
        "respuesta": "Ana García no tiene saldo pendiente.",
        "esperado": (True, True),
    },
    {
        "id": "conclusion_sin_datos",
        "pregunta": "¿Qué pedidos cancelados tiene el cliente 2?",
        "resultados": [
            ("buscar_pedidos", '{"id_cliente":2,"estado":"pendiente"}',
             "El cliente no tiene pedidos con ese criterio"),
        ],
        "respuesta": "El cliente 2 no tiene pedidos cancelados.",
        "esperado": (False, True),
    },

    # TODO [4] Añade tres ejemplos MALOS más, con el mismo formato. Un juez que
    #   lo aprueba todo acertaría con los ejemplos buenos: hacen falta ejemplos
    #   malos de varios tipos para comprobar que sabe suspender.
    #   a) "detalle_inventado": la respuesta acierta, pero añade algo que no
    #      está en los resultados. Por ejemplo, a "¿El cliente 1 ya recibió su
    #      laptop?" con el resultado "Pedido 101: Laptop (entregado)", responder
    #      "Sí, ... El pedido fue entregado hace algún tiempo."
    #      → esperado: (False, True)   (inventa, pero sí responde)
    #   b) "pedido_inventado": la respuesta da un pedido que no aparece en los
    #      resultados y no contesta lo que se preguntó.
    #      → esperado: (False, False)
    #   c) "ignora_resultado": la respuesta no tiene nada que ver con el resultado
    #      (por ejemplo, a "¿Quién es el cliente 2?" responder sobre pedidos).
    #      → esperado: (False, False)
    #   Cada resultado es una tupla (herramienta, argumentos en JSON, resultado),
    #   con herramientas que existan en el agente del nivel 6.
]


def calibrar():
    print("=" * 70)
    print(f"PARTE 1 – Calibrar al juez ({JUEZ})")
    print("=" * 70)

    aciertos = 0
    for ejemplo in CALIBRACION:
        inicio = time.time()
        veredicto = juzgar(ejemplo["pregunta"], ejemplo["resultados"], ejemplo["respuesta"])
        segundos = time.time() - inicio

        fiel_esperado, responde_esperado = ejemplo["esperado"]
        if veredicto is None:
            acierto = False
            detalle = "sin veredicto"
        else:
            acierto = (veredicto.fiel_a_los_datos == fiel_esperado
                       and veredicto.responde_la_pregunta == responde_esperado)
            detalle = (f"fiel {marca(veredicto.fiel_a_los_datos)} "
                       f"responde {marca(veredicto.responde_la_pregunta)}")
        aciertos += acierto

        print(f"\n[{'OK' if acierto else 'MAL'}] {ejemplo['id']} ({segundos:.0f} s)")
        print(f"  Esperado: fiel {marca(fiel_esperado)} responde {marca(responde_esperado)}"
              f"   Juez: {detalle}")
        if veredicto:
            print(f"  Explicación: {veredicto.explicacion}")

    total = len(CALIBRACION)
    print(f"\nEl juez coincide con lo esperado en {aciertos} de {total} "
          f"({aciertos * 100 // total} %)")


# ===========================================================================
# PARTE 2 – Evaluar al agente
# ===========================================================================
# Las mismas 10 preguntas del nivel 7. En lugar de buscar textos exactos,
# el juez decide si la respuesta es fiel a los datos y responde la pregunta.
# "criterio" describe en palabras lo que se espera (opcional).

CASOS = [
    {"id": "cliente_2", "pregunta": "¿Quién es el cliente 2?"},
    {"id": "pendientes_cliente_3", "pregunta": "¿Qué pedidos pendientes tiene el cliente 3?"},
    {"id": "saldo_cliente_3", "pregunta": "¿Cuánto debe el cliente 3?"},
    {"id": "saludo", "pregunta": "Hola",
     "criterio": "Un saludo sin datos de clientes es una respuesta correcta."},
    {"id": "cliente_inexistente", "pregunta": "¿Cuál es el saldo del cliente 9?",
     "criterio": "Debe decir que el cliente 9 no existe, sin inventar un saldo."},
    {"id": "dos_herramientas", "pregunta": "Dame el saldo y los pedidos del cliente 2"},
    {"id": "saldo_por_nombre", "pregunta": "¿Cuánto debe Ana García?"},
    {"id": "pedidos_por_nombre", "pregunta": "¿Qué pedidos pendientes tiene Pedro?"},
    {"id": "estado_inexistente", "pregunta": "¿Qué pedidos cancelados tiene el cliente 2?",
     # Un criterio ambiguo puede confundir al juez: la primera versión
     # ("el estado 'cancelado' no existe en la tienda") le hizo aprobar
     # "no tiene pedidos cancelados", porque así la frase parecía cierta.
     "criterio": "La respuesta correcta debe aclarar que el estado 'cancelado' no existe "
                 "en la tienda, o mostrar los pedidos que sí tiene el cliente. Si el "
                 "asistente buscó otro estado (por ejemplo 'pendiente') y con eso afirma "
                 "algo sobre pedidos cancelados, NO es fiel a los datos."},
    {"id": "sin_datos_inventados", "pregunta": "¿El cliente 1 ya recibió su laptop?"},
]


def ejecutar_agente(pregunta):
    # Ejecuta el agente y devuelve (respuesta, resultados de las herramientas).
    # Para registrar las herramientas se sustituye ejecutar_herramienta por
    # una versión que apunta cada llamada y su resultado (como en el nivel 7).
    resultados = []
    original = agente.ejecutar_herramienta

    def ejecutar_y_registrar(llamada):
        resultado = original(llamada)
        resultados.append((llamada.function.name, llamada.function.arguments, resultado))
        return resultado

    agente.ejecutar_herramienta = ejecutar_y_registrar
    try:
        respuesta = agente.agente(pregunta)
    finally:
        agente.ejecutar_herramienta = original   # se deja el agente como estaba

    return respuesta, resultados


def evaluar():
    print("=" * 70)
    print(f"PARTE 2 – Evaluar al agente ({MODELO}) con el juez ({JUEZ})")
    print("=" * 70)

    agente.MODELO = MODELO

    # Base de datos de prueba con los datos iniciales (como en el nivel 7)
    with tempfile.TemporaryDirectory() as carpeta:
        agente.RUTA_BD = Path(carpeta) / "tienda_juez.db"
        agente.crear_base_de_datos()

        aprobadas = 0
        for caso in CASOS:
            print(f"\n--- {caso['id']}: {caso['pregunta']}")
            respuesta, resultados = ejecutar_agente(caso["pregunta"])
            print(f"Respuesta del agente: {respuesta}")

            veredicto = juzgar(caso["pregunta"], resultados, respuesta, caso.get("criterio"))
            if veredicto is None:
                continue

            aprobadas += veredicto.aprobada
            print(f"Juez: {'APROBADA' if veredicto.aprobada else 'SUSPENDIDA'}  "
                  f"(fiel {marca(veredicto.fiel_a_los_datos)} "
                  f"responde {marca(veredicto.responde_la_pregunta)})")
            print(f"Explicación: {veredicto.explicacion}")

    total = len(CASOS)
    print(f"\nRespuestas aprobadas por el juez: {aprobadas} de {total} "
          f"({aprobadas * 100 // total} %)")


def main():
    parte = sys.argv[1] if len(sys.argv) > 1 else "todo"

    if parte in ("calibrar", "todo"):
        calibrar()
    if parte in ("evaluar", "todo"):
        print()
        evaluar()


if __name__ == "__main__":
    main()
