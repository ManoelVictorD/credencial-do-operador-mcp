"""Ferramentas e caso versionado."""

import json

from credencial_do_operador_mcp import tools
from credencial_do_operador_mcp.caso import carregar_caso
from credencial_do_operador_mcp.credenciais import Registro


def test_caso_com_fonte_e_nao_publicado():
    caso = carregar_caso()
    assert "36 CVEs" in caso["resumo"]
    assert caso["nao_publicado"]["versao_corrigida"] is None
    assert caso["valido_ate"] >= "2026-12-31"


def test_admin_verifica_configuracao():
    r = Registro()
    r.registrar("bia", "token-admin-longo-123456", {"leitura", "admin", "auditoria"})
    tools.configurar_registro(r)
    bia = r.autenticar("Bearer token-admin-longo-123456")
    corpo = json.loads(tools.verificar_configuracao(bia))
    assert corpo["anonimo_executa_ferramenta"] is False
    assert corpo["usuarios_registrados"][0]["id"] == "bia"
    assert "token-admin" not in tools.verificar_configuracao(bia)
    assert json.loads(tools.consultar_auditoria(bia))["ok"] is True


def test_caso_lido_do_pacote_sem_importlib_resources():
    from pathlib import Path

    raiz = Path(__file__).resolve().parents[1]
    fonte = (raiz / "src/credencial_do_operador_mcp/caso.py").read_text(encoding="utf-8")
    assert "importlib" not in fonte
    assert "nosemgrep" not in fonte
    assert carregar_caso()["valido_ate"] >= "2026-12-31"
