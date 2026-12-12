# conftest.py de los tests de verificación: pytest lo lee antes de los tests.
#
# Por defecto los tests revisan TU código, en la carpeta ejercicios/.
# Con la opción --solucion revisan la carpeta solucion/ (sirve para ver
# que los tests funcionan, o para comparar):
#
#   pytest tests/test_nivel_01.py              ← revisa ejercicios/
#   pytest tests/test_nivel_01.py --solucion   ← revisa solucion/

import importlib.util
import urllib.request
from pathlib import Path
from types import SimpleNamespace

import pytest


RAIZ = Path(__file__).resolve().parent.parent
URL_SERVIDOR = "http://localhost:1234/v1/models"


def pytest_addoption(parser):
    parser.addoption(
        "--solucion",
        action="store_true",
        help="verifica la carpeta solucion/ en lugar de ejercicios/",
    )


def carpeta_a_verificar(config):
    return RAIZ / ("solucion" if config.getoption("--solucion") else "ejercicios")


def pytest_report_header(config):
    # Se muestra al principio de la ejecución: así se sabe qué carpeta se revisa
    return f"Carpeta verificada: {carpeta_a_verificar(config).name}/"


@pytest.fixture(scope="session")
def carpeta(request):
    """La carpeta que se verifica: ejercicios/ (o solucion/ con --solucion)."""
    return carpeta_a_verificar(request.config)


@pytest.fixture(scope="module")
def cargar(request):
    """Importa un archivo del nivel (p. ej. "01_agente_basico.py") y lo devuelve como módulo.

    Los nombres empiezan por un número, así que no se pueden importar con
    "import": se cargan desde su ruta, igual que en 07_tests_evaluacion.py.
    """
    carpeta = carpeta_a_verificar(request.config)

    def _cargar(nombre_archivo):
        ruta = carpeta / nombre_archivo
        if not ruta.exists():
            pytest.fail(f"No existe el archivo {ruta}")
        especificacion = importlib.util.spec_from_file_location(ruta.stem, ruta)
        modulo = importlib.util.module_from_spec(especificacion)
        especificacion.loader.exec_module(modulo)
        return modulo

    return _cargar


class ClienteFalso:
    """Imita al cliente de OpenAI sin llamar a LM Studio.

    Guarda los argumentos de cada llamada a chat.completions.create
    (la última en .llamada, todas en .llamadas) y responde con texto:
    - si `respuesta` es un texto, responde siempre lo mismo;
    - si es una lista, responde sus elementos en orden (uno por llamada)
      y después repite el último.
    Cada elemento es un texto (respuesta final del modelo) o un mensaje
    ya construido, p. ej. el que crea la fixture pide_herramientas.
    """

    def __init__(self, respuesta):
        self.respuestas = respuesta if isinstance(respuesta, list) else [respuesta]
        self.llamada = None
        self.llamadas = []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))

    def _create(self, **argumentos):
        # Copia de la lista de mensajes: el programa puede seguir añadiendo
        # mensajes a la misma lista después de la llamada
        if "messages" in argumentos:
            argumentos = {**argumentos, "messages": list(argumentos["messages"])}
        self.llamada = argumentos
        self.llamadas.append(argumentos)
        mensaje = self.respuestas[min(len(self.llamadas), len(self.respuestas)) - 1]
        if isinstance(mensaje, BaseException):   # simula un error del servidor
            raise mensaje
        if mensaje is None or isinstance(mensaje, str):
            mensaje = SimpleNamespace(content=mensaje, tool_calls=None)
        return SimpleNamespace(choices=[SimpleNamespace(message=mensaje)])


@pytest.fixture
def pide_herramientas():
    """Construye un mensaje del modelo que pide herramientas (tool_calls).

    Uso: pide_herramientas(("buscar_cliente", '{"id_cliente": 2}'), ...)
    Cada petición recibe un id: "llamada_1", "llamada_2"...
    """

    def _crear(*peticiones):
        tool_calls = [
            SimpleNamespace(
                id=f"llamada_{n}",
                type="function",
                function=SimpleNamespace(name=nombre, arguments=argumentos),
            )
            for n, (nombre, argumentos) in enumerate(peticiones, start=1)
        ]
        return SimpleNamespace(content=None, tool_calls=tool_calls)

    return _crear


@pytest.fixture
def cliente_falso(monkeypatch):
    """Sustituye el client del módulo por un ClienteFalso que responde `respuesta`."""

    def _poner(modulo, respuesta):
        falso = ClienteFalso(respuesta)
        monkeypatch.setattr(modulo, "client", falso)
        return falso

    return _poner


@pytest.fixture
def entrada_usuario(monkeypatch):
    """Simula lo que el usuario escribe cuando el programa llama a input()."""

    def _poner(texto):
        monkeypatch.setattr("builtins.input", lambda *_: texto)

    return _poner


@pytest.fixture(scope="session")
def servidor():
    """Los tests con el modelo real se saltan (skip) si LM Studio no responde."""
    try:
        urllib.request.urlopen(URL_SERVIDOR, timeout=3)
    except OSError:   # incluye "conexión rechazada" y el tiempo de espera agotado
        pytest.skip("LM Studio no responde en localhost:1234: enciende el servidor para este test")
