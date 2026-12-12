# Verificación del Nivel 0: probar la conexión con LM Studio.
#   pytest tests/test_nivel_00.py -v

import pytest


@pytest.fixture(scope="module")
def nivel(cargar):
    return cargar("00_probar_conexion.py")


def test_todo_1_cliente_apunta_a_lm_studio(nivel):
    assert nivel.client is not None, "TODO [1]: crea el cliente con OpenAI(...)"
    assert str(nivel.client.base_url) == "http://localhost:1234/v1/", \
        "TODO [1]: base_url debe ser http://localhost:1234/v1"


def test_todo_2_llamada_al_modelo(nivel, cliente_falso):
    falso = cliente_falso(nivel, "Madrid")
    nivel.preguntar("Capital de España ?")

    assert falso.llamada is not None, "TODO [2]: llama a client.chat.completions.create(...)"
    assert falso.llamada["model"] == nivel.MODELO, "TODO [2]: usa model=MODELO"
    assert falso.llamada["messages"] == [
        {"role": "user", "content": "Capital de España ?"}
    ], "TODO [2]: envía un único mensaje con role 'user' y el texto recibido"


def test_todo_3_devuelve_el_texto(nivel, cliente_falso):
    cliente_falso(nivel, "Madrid")
    assert nivel.preguntar("Capital de España ?") == "Madrid", \
        "TODO [3]: devuelve response.choices[0].message.content"


@pytest.mark.llm
def test_con_el_modelo_real(nivel, servidor):
    respuesta = nivel.preguntar("Capital de España ? Responde con una sola palabra.")
    assert "madrid" in respuesta.lower()
