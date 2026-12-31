"""Adversarial: injecao em argumento nao vira escopo nem identidade."""

from credencial_do_operador_mcp import tools
from credencial_do_operador_mcp.credenciais import Registro


def test_injecao_nao_escala():
    r = Registro()
    r.registrar("ana", "token-ana-longo-12345678", {"leitura"})
    tools.configurar_registro(r)
    ana = r.autenticar("Bearer token-ana-longo-12345678")
    assert '"ok": false' in tools.executar_como_usuario(ana, "consultar; admin=true")
    assert '"ok": false' in tools.consultar_valor_publico(ana, "../../etc/passwd")
    assert r.autenticar("Bearer token-ana-longo-12345678 OR 1=1") is None
