"""HTTP: toda rota de ferramenta exige usuario, inclusive SSE."""

import json
import threading
import urllib.error
import urllib.request

import pytest

from credencial_do_operador_mcp import tools
from credencial_do_operador_mcp.credenciais import Registro
from credencial_do_operador_mcp.http_server import criar_servidor

TOKEN = "token-http-bem-longo-123456"


@pytest.fixture()
def servidor():
    r = Registro()
    r.registrar("ana", TOKEN, {"leitura", "execucao"})
    tools.configurar_registro(r)
    srv = criar_servidor("127.0.0.1", 0, registro=r)
    fio = threading.Thread(target=srv.serve_forever, daemon=True)
    fio.start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()


def pedir(url, metodo="GET", corpo=None, token=None):
    dados = json.dumps(corpo).encode() if corpo is not None else None
    req = urllib.request.Request(url, data=dados, method=metodo)
    if dados:
        req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as erro:
        return erro.code, json.loads(erro.read() or b"{}")


def test_healthz_publico_minimo(servidor):
    status, corpo = pedir(servidor + "/healthz")
    assert status == 200 and corpo["ok"] is True


def test_sem_token_nada_executa(servidor):
    chamada = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": "executar_como_usuario", "arguments": {"acao": "consultar"}},
    }
    assert pedir(servidor + "/mcp", "POST", chamada)[0] == 401
    assert pedir(servidor + "/mcp", "GET")[0] == 401
    assert pedir(servidor + "/quem-sou")[0] == 401
    assert pedir(servidor + "/mcp", "POST", chamada, token="errado-errado-errado")[0] == 401


def test_com_token_executa_como_usuario(servidor):
    chamada = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": "executar_como_usuario", "arguments": {"acao": "consultar", "alvo": "x"}},
    }
    status, corpo = pedir(servidor + "/mcp", "POST", chamada, token=TOKEN)
    assert status == 200
    assert "ana" in corpo["result"]["content"][0]["text"]
    status, corpo = pedir(servidor + "/quem-sou", token=TOKEN)
    assert corpo["usuario"] == "ana"
    status, corpo = pedir(servidor + "/mcp", "POST", {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, token=TOKEN)
    assert len(corpo["result"]["tools"]) == 7
