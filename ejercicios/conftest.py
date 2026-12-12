# conftest.py: pytest lee este archivo automáticamente antes de los tests.
# Aquí se añade un resumen con el PORCENTAJE DE ACIERTOS al final de la
# ejecución (pytest, por sí solo, solo muestra cuántos tests pasaron y fallaron).

import os
from collections import Counter

# Mismo valor por defecto que en 07_tests_evaluacion.py
MODELO = os.environ.get("MODELO", "qwen2.5-7b-instruct-1m")


def porcentaje(aciertos, total):
    return f"{aciertos} de {total} ({aciertos * 100 // total} %)"


def pytest_terminal_summary(terminalreporter):
    # pytest llama a esta función ("hook") al terminar, antes del resumen final.
    # terminalreporter.stats guarda los resultados agrupados: "passed", "failed"...

    unitarios = Counter()          # cuenta "passed" y "failed" de los tests unitarios
    evaluacion = Counter()         # lo mismo, para los tests con el modelo (marca llm)
    fallos_por_caso = Counter()    # casos de la evaluación que fallaron, y cuántas veces
    veces_por_caso = Counter()     # cuántas veces se ejecutó cada caso
    conocidos = set()              # casos marcados xfail (fallos conocidos)

    # Un fallo conocido (xfailed) sigue siendo un error del agente: cuenta
    # como fallo. Un xpassed es un fallo conocido que esta vez acertó.
    for estado, resultado in (("passed", "passed"), ("failed", "failed"),
                              ("xfailed", "failed"), ("xpassed", "passed")):
        for informe in terminalreporter.stats.get(estado, []):
            if informe.when != "call":     # solo cuenta el test en sí, no su preparación
                continue

            if "llm" in informe.keywords:
                evaluacion[resultado] += 1
                # nodeid: "07_tests_evaluacion.py::test_agente[cliente_2-1]"
                #   → caso "cliente_2", repetición 1
                caso = informe.nodeid.split("[")[1].rstrip("]").rsplit("-", 1)[0]
                veces_por_caso[caso] += 1
                if estado.startswith("x"):
                    conocidos.add(caso)
                if resultado == "failed":
                    fallos_por_caso[caso] += 1
            else:
                unitarios[resultado] += 1

    total_unitarios = unitarios["passed"] + unitarios["failed"]
    total_evaluacion = evaluacion["passed"] + evaluacion["failed"]

    if total_unitarios:
        terminalreporter.write_sep("=", "Tests unitarios (sin el modelo)")
        terminalreporter.write_line(
            "Aciertos: " + porcentaje(unitarios["passed"], total_unitarios))

    if total_evaluacion:
        terminalreporter.write_sep("=", f"Evaluación del agente ({MODELO})")
        terminalreporter.write_line(
            "Aciertos: " + porcentaje(evaluacion["passed"], total_evaluacion))

        if fallos_por_caso:
            terminalreporter.write_line("Fallos:")
            for caso, veces in fallos_por_caso.items():
                aviso = " (fallo conocido, xfail)" if caso in conocidos else ""
                terminalreporter.write_line(
                    f"  - {caso}: falló {veces} de {veces_por_caso[caso]} veces{aviso}")
