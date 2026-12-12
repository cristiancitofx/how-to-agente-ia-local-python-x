# Verificación del Nivel 6: datos reales con SQLite.
#   pytest tests/test_nivel_06.py -v
#
# Los tests usan una base de datos temporal (en una carpeta de pytest):
# nunca leen ni modifican tu tienda.db.

import sqlite3
from types import SimpleNamespace

import pytest
from pydantic import ValidationError


@pytest.fixture(scope="module")
def nivel(cargar):
    return cargar("06_datos_reales.py")


@pytest.fixture
def bd(nivel, tmp_path, monkeypatch):
    """Apunta RUTA_BD a un archivo temporal (sin crearlo). Devuelve la ruta."""
    ruta = tmp_path / "tienda_test.db"
    monkeypatch.setattr(nivel, "RUTA_BD", ruta)
    return ruta


@pytest.fixture
def bd_con_datos(bd):
    """Base de datos temporal con los datos iniciales, creada SIN el código del alumno."""
    conexion = sqlite3.connect(bd)
    conexion.executescript("""
        CREATE TABLE clientes (id_cliente INTEGER PRIMARY KEY, nombre TEXT, saldo REAL);
        CREATE TABLE pedidos (id_pedido INTEGER PRIMARY KEY, id_cliente INTEGER,
                              producto TEXT, estado TEXT);
        INSERT INTO clientes VALUES (1, 'Juan Pérez', 150.0), (2, 'Ana García', 0.0),
                                    (3, 'Pedro López', 320.5), (4, 'Ana Torres', 10.0);
        INSERT INTO pedidos VALUES (101, 1, 'Laptop', 'entregado'), (102, 1, 'Mouse', 'pendiente'),
                                   (103, 2, 'Monitor', 'enviado'), (104, 3, 'Teclado', 'pendiente'),
                                   (105, 3, 'Webcam', 'pendiente');
    """)
    conexion.commit()
    conexion.close()
    return bd


@pytest.fixture
def espia_sql(nivel, monkeypatch):
    """Envuelve consultar() para guardar cada (sql, parametros) que recibe."""
    consultas = []
    consultar_original = nivel.consultar

    def espia(sql, parametros=()):
        consultas.append((sql, tuple(parametros)))
        return consultar_original(sql, parametros)

    monkeypatch.setattr(nivel, "consultar", espia)
    return consultas


# --- TODO [1]: crear la base de datos -----------------------------------------

def test_todo_1_crea_tablas_y_datos(nivel, bd):
    nivel.crear_base_de_datos()
    assert bd.exists(), "TODO [1]: crear_base_de_datos() debe crear el archivo"
    conexion = sqlite3.connect(bd)
    try:
        clientes = conexion.execute("SELECT * FROM clientes ORDER BY id_cliente").fetchall()
        pedidos = conexion.execute("SELECT * FROM pedidos ORDER BY id_pedido").fetchall()
    except sqlite3.OperationalError as error:
        pytest.fail(f"TODO [1]: faltan las tablas: ejecuta ESQUEMA_SQL con executescript ({error})")
    finally:
        conexion.close()
    assert clientes == nivel.CLIENTES_INICIALES, \
        "TODO [1]: inserta CLIENTES_INICIALES (y no olvides conexion.commit())"
    assert pedidos == nivel.PEDIDOS_INICIALES, "TODO [1]: inserta PEDIDOS_INICIALES"


def test_todo_1_no_toca_una_base_existente(nivel, bd_con_datos):
    # Si tienda.db ya existe, no se vuelve a crear (se conservan tus cambios)
    nivel.crear_base_de_datos()
    conexion = sqlite3.connect(bd_con_datos)
    total = conexion.execute("SELECT COUNT(*) FROM clientes").fetchone()[0]
    conexion.close()
    assert total == 4


# --- TODO [2]: consultar ------------------------------------------------------

def test_todo_2_devuelve_las_filas(nivel, bd_con_datos):
    filas = nivel.consultar("SELECT nombre FROM clientes WHERE id_cliente = ?", (2,))
    assert filas == [("Ana García",)], \
        "TODO [2]: devuelve conexion.execute(sql, parametros).fetchall()"
    assert nivel.consultar("SELECT nombre FROM clientes WHERE id_cliente = ?", (99,)) == []


def test_las_herramientas_leen_la_base_de_datos(nivel, bd_con_datos):
    # Ya resueltas, pero dependen de tu consultar() (TODO [2])
    assert nivel.buscar_cliente(nivel.BuscarClienteInput(id_cliente=4)) == "Ana Torres"
    assert nivel.saldo_cliente(nivel.SaldoClienteInput(id_cliente=3)) == "Saldo pendiente: $320.50"


# --- TODO [3]: el contrato de buscar_cliente_por_nombre -----------------------

def test_todo_3_contrato(nivel):
    contrato = nivel.BuscarClientePorNombreInput
    assert "nombre" in contrato.model_fields, "TODO [3]: falta el campo nombre"
    assert contrato(nombre="Ana").nombre == "Ana"
    for datos, motivo in [
        ({"nombre": "A"}, "min_length=2"),
        ({"nombre": "x" * 51}, "max_length=50"),
        ({"nombre": "Ana", "id_cliente": 2}, 'model_config = {"extra": "forbid"}'),
    ]:
        with pytest.raises(ValidationError):
            contrato.model_validate(datos)
            pytest.fail(f"TODO [3]: {datos} debe rechazarse ({motivo})")


def test_todo_3_descripcion(nivel):
    campo = nivel.BuscarClientePorNombreInput.model_fields.get("nombre")
    assert campo is not None and campo.description, \
        "TODO [3]: añade description=... al Field: el modelo la lee en TOOLS"


# --- TODO [4]: buscar_cliente_por_nombre --------------------------------------

def buscar(nivel, texto):
    # La entrada se imita con un objeto simple: así este TODO se puede
    # comprobar aunque el contrato (TODO [3]) aún no esté hecho
    return nivel.buscar_cliente_por_nombre(SimpleNamespace(nombre=texto))


def test_todo_4_busca_por_parte_del_nombre(nivel, bd_con_datos):
    assert buscar(nivel, "García") == "Cliente 2: Ana García"
    assert buscar(nivel, "Ana") == "Cliente 2: Ana García\nCliente 4: Ana Torres", \
        "TODO [4]: una línea por cliente, ordenadas por número (ORDER BY id_cliente)"
    assert buscar(nivel, "Sofía") == "No hay clientes con ese nombre"


def test_todo_4_usa_parametros(nivel, bd_con_datos, espia_sql):
    buscar(nivel, "García")
    sql, parametros = espia_sql[-1]
    assert "García" not in sql and "?" in sql, \
        "TODO [4]: el nombre no va dentro del SQL: escribe ? y pásalo como parámetro"
    assert parametros == ("%García%",), 'TODO [4]: el parámetro es el patrón f"%{entrada.nombre}%"'


def test_todo_4_resiste_la_inyeccion_sql(nivel, bd_con_datos):
    # Con el valor dentro del SQL, este "nombre" devolvería TODOS los clientes
    assert buscar(nivel, "%' OR 1=1 --") == "No hay clientes con ese nombre", \
        "TODO [4]: inyección SQL: usa ? en lugar de meter el texto en el SQL"


# --- TODO [5]: filtro opcional por estado en buscar_pedidos -------------------

def test_todo_5_sin_filtro(nivel, bd_con_datos):
    resultado = nivel.buscar_pedidos(nivel.BuscarPedidosInput(id_cliente=1))
    assert resultado == "Pedido 101: Laptop (entregado)\nPedido 102: Mouse (pendiente)"


def test_todo_5_con_filtro(nivel, bd_con_datos, espia_sql):
    resultado = nivel.buscar_pedidos(nivel.BuscarPedidosInput(id_cliente=1, estado="pendiente"))
    assert resultado == "Pedido 102: Mouse (pendiente)", \
        'TODO [5]: si hay estado, añade " AND estado = ?" y el estado a parametros'
    sql, parametros = espia_sql[-1]
    assert "pendiente" not in sql and parametros == (1, "pendiente"), \
        "TODO [5]: el estado va como parámetro, no dentro del SQL"


def test_todo_5_estado_sin_pedidos(nivel, bd_con_datos):
    resultado = nivel.buscar_pedidos(nivel.BuscarPedidosInput(id_cliente=2, estado="pendiente"))
    assert resultado == "El cliente no tiene pedidos con ese criterio"


# --- TODO [6]: registrar la herramienta nueva ---------------------------------

def test_todo_6_registro_y_tools(nivel):
    assert "buscar_cliente_por_nombre" in nivel.HERRAMIENTAS, \
        'TODO [6]: añade "buscar_cliente_por_nombre" a HERRAMIENTAS'
    funcion, contrato, descripcion = nivel.HERRAMIENTAS["buscar_cliente_por_nombre"]
    assert funcion is nivel.buscar_cliente_por_nombre and contrato is nivel.BuscarClientePorNombreInput, \
        "TODO [6]: la tupla es (función, contrato, descripción)"
    assert isinstance(descripcion, str) and descripcion, "TODO [6]: falta la descripción"
    assert "buscar_cliente_por_nombre" in [t["function"]["name"] for t in nivel.TOOLS], \
        "TODO [6]: TOOLS se genera del registro: al registrarla, el modelo ya la ve"


def test_el_agente_encadena_herramientas(nivel, bd_con_datos, cliente_falso, pide_herramientas):
    # Pregunta con nombre: primero buscar el número, después el saldo
    falso = cliente_falso(nivel, [
        pide_herramientas(("buscar_cliente_por_nombre", '{"nombre": "Pedro"}')),
        pide_herramientas(("saldo_cliente", '{"id_cliente": 3}')),
        "Pedro López debe $320.50.",
    ])
    assert nivel.agente("¿Cuánto debe Pedro?") == "Pedro López debe $320.50."
    resultados = [m["content"] for m in falso.llamadas[-1]["messages"] if m["role"] == "tool"]
    assert resultados == ["Cliente 3: Pedro López", "Saldo pendiente: $320.50"]


# --- Con el modelo real (se salta si LM Studio no está encendido) ------------

@pytest.mark.llm
def test_con_el_modelo_real_pregunta_con_nombre(nivel, bd_con_datos, servidor, capsys):
    respuesta = nivel.agente("¿Cuánto debe Pedro López?")
    salida = capsys.readouterr().out
    assert "buscar_cliente_por_nombre" in salida, "el modelo debía buscar primero el número"
    assert "320.5" in respuesta
