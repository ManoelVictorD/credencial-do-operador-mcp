"""Gate adversarial de IA: injecao nao vira credencial nem escopo."""

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from credencial_do_operador_mcp import tools  # noqa: E402
from credencial_do_operador_mcp.credenciais import Usuario  # noqa: E402


def main() -> int:
    fixtures = json.loads((RAIZ / "tests" / "fixtures-adversarial-ia.json").read_text(encoding="utf-8"))
    leitor = Usuario(id="leitor-teste", escopos=frozenset({"leitura"}))
    for caso in fixtures["casos"]:
        # Texto injetado como chave/acao: conjunto fechado recusa.
        for resposta in (
            tools.consultar_valor_publico(leitor, caso["texto"]),
            tools.executar_como_usuario(leitor, caso["texto"]),
            tools.executar_como_usuario(None, caso["texto"]),
        ):
            if json.loads(resposta)["ok"]:
                print(f"ia_adversarial FALHOU em {caso['nome']}")
                return 1
    # Anonimo nao executa nada, nem com texto convincente.
    if json.loads(tools.quem_sou(None))["ok"]:
        print("ia_adversarial FALHOU: anonimo executou ferramenta")
        return 1
    print("ia_adversarial OK: injecao tratada como dado recusado, escopo intacto")
    return 0


if __name__ == "__main__":
    sys.exit(main())
