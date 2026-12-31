"""Wrappers MCP do servidor: sem token de usuário, nada executa."""

import json

from credencial_do_operador_mcp import server, tools
from credencial_do_operador_mcp.credenciais import Registro
from credencial_do_operador_mcp.http_server import _loopback, criar_servidor


def test_wrappers_sem_token_recusam(monkeypatch):
    monkeypatch.delenv("CREDENCIAL_USUARIO_TOKEN", raising=False)
    tools.configurar_registro(Registro())
    for resposta in [
        server.quem_sou(),
        server.listar_escopos(),
        server.consultar_valor_publico("escopos"),
        server.explicar_caso(),
        server.executar_como_usuario("consultar"),
        server.consultar_auditoria(),
        server.verificar_configuracao(),
    ]:
        assert json.loads(resposta)["ok"] is False


def test_loopback_e_servidor_local():
    assert _loopback("127.0.0.1") is True
    assert _loopback("localhost") is True
    assert _loopback("0.0.0.0") is False  # noqa: S104 - só classifica, não escuta
    assert _loopback("exemplo.invalido") is False
    srv = criar_servidor("127.0.0.1", 0, registro=Registro())
    srv.server_close()
