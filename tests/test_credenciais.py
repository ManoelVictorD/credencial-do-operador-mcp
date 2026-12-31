"""Autenticacao por usuario, fallback recusado, escopo e expiracao."""

import time

import pytest

from credencial_do_operador_mcp import auditoria, rate_limit, tools
from credencial_do_operador_mcp.credenciais import (
    ConfiguracaoRecusada,
    Registro,
    hash_token,
    recusar_fallback_global,
    registro_de_ambiente,
)

TOKEN = "token-de-usuario-bem-longo-123"


def registro() -> Registro:
    r = Registro()
    r.registrar("ana", TOKEN, {"leitura", "execucao"})
    r.registrar("bia", "outro-token-longo-456789", {"leitura", "auditoria", "admin"})
    return r


def test_token_valido_e_invalido():
    r = registro()
    assert r.autenticar(f"Bearer {TOKEN}").id == "ana"
    assert r.autenticar("Bearer errado-errado-errado") is None
    assert r.autenticar(None) is None
    assert r.autenticar(TOKEN) is None
    assert r.autenticar("Bearer ") is None


def test_token_nunca_guardado_em_claro():
    r = registro()
    assert TOKEN not in repr(r._por_hash)
    assert hash_token(TOKEN) in r._por_hash


def test_expiracao_e_revogacao():
    r = Registro()
    r.registrar("ana", TOKEN, {"leitura"}, expira_em=time.time() - 1)
    assert r.autenticar(f"Bearer {TOKEN}") is None
    r.registrar("ana", TOKEN, {"leitura"})
    assert r.revogar("ana") == 1
    assert r.autenticar(f"Bearer {TOKEN}") is None


def test_fallback_global_recusado():
    with pytest.raises(ConfiguracaoRecusada):
        recusar_fallback_global({"CREDENCIAL_GLOBAL": "x"})
    with pytest.raises(ConfiguracaoRecusada):
        registro_de_ambiente({"MCP_FALLBACK_TOKEN": "x"})
    recusar_fallback_global({})


def test_registro_de_ambiente_e_erros():
    r = registro_de_ambiente(
        {"CREDENCIAL_USUARIOS_JSON": '[{"id":"ana","token":"' + TOKEN + '","escopos":["leitura"]}]'}
    )
    assert r.autenticar(f"Bearer {TOKEN}").id == "ana"
    assert registro_de_ambiente({}).usuarios() == []
    with pytest.raises(ConfiguracaoRecusada):
        registro_de_ambiente({"CREDENCIAL_USUARIOS_JSON": "lixo"})
    with pytest.raises(ConfiguracaoRecusada):
        Registro().registrar("ana", "curto", {"leitura"})
    with pytest.raises(ConfiguracaoRecusada):
        Registro().registrar("ana", TOKEN, {"tudo"})
    with pytest.raises(ConfiguracaoRecusada):
        Registro().registrar("", TOKEN, {"leitura"})


def test_anonimo_nunca_executa_e_escopo_manda():
    auditoria.limpar()
    rate_limit.limpar()
    tools.configurar_registro(registro())
    ana = tools.registro().autenticar(f"Bearer {TOKEN}")
    assert '"ok": false' in tools.quem_sou(None)
    assert '"ok": false' in tools.executar_como_usuario(None, "consultar")
    assert '"ok": true' in tools.quem_sou(ana)
    assert '"ok": false' in tools.consultar_auditoria(ana)
    resultado = tools.executar_como_usuario(ana, "consultar", "relatorio")
    assert '"executado_como": "ana"' in resultado
    assert '"credencial_do_operador_usada": false' in resultado
    assert '"ok": false' in tools.executar_como_usuario(ana, "apagar-tudo")
    assert '"ok": false' in tools.consultar_valor_publico(ana, "segredo")
    assert '"ok": true' in tools.explicar_caso(ana)
    assert '"ok": true' in tools.listar_escopos(ana)
