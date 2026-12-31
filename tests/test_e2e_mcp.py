"""E2E MCP real por stdio: listar ferramentas e chamar cada uma."""

import asyncio
import json
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

RAIZ = Path(__file__).resolve().parents[1]


async def test_e2e_stdio_ferramentas():
    await asyncio.wait_for(_fluxo_stdio(), timeout=60)


async def _fluxo_stdio():
    ambiente = dict(os.environ)
    ambiente["PYTHONPATH"] = str(RAIZ / "src")
    parametros = StdioServerParameters(
        command=sys.executable,
        args=["-m", "credencial_do_operador_mcp", "--transporte", "stdio"],
        env=ambiente,
    )
    async with stdio_client(parametros) as (leitura, escrita):
        async with ClientSession(leitura, escrita) as sessao:
            await sessao.initialize()
            nomes = {f.name for f in (await sessao.list_tools()).tools}
            assert nomes == {
                "quem_sou",
                "listar_escopos",
                "consultar_valor_publico",
                "explicar_caso",
                "executar_como_usuario",
                "consultar_auditoria",
                "verificar_configuracao",
            }
            # Sem token de usuario no ambiente, nem stdio executa ferramenta.
            resultado = await sessao.call_tool("executar_como_usuario", {"acao": "consultar"})
            assert json.loads(resultado.content[0].text)["ok"] is False
            resultado = await sessao.call_tool("quem_sou", {})
            assert json.loads(resultado.content[0].text)["ok"] is False
            for nome, args in [
                ("listar_escopos", {}),
                ("consultar_valor_publico", {"chave": "escopos"}),
                ("explicar_caso", {}),
                ("consultar_auditoria", {}),
                ("verificar_configuracao", {}),
            ]:
                resultado = await sessao.call_tool(nome, args)
                assert json.loads(resultado.content[0].text)["ok"] is False, nome
