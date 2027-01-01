# Modelo de ameaças: credencial-do-operador-mcp

## Ativos
Credenciais dos usuários, escopos, auditoria e a garantia de que ninguém executa como operador.

## Ameaças e controles
- **Bypass SSE sem autenticação (o caso de origem):** GET /mcp exige o mesmo Bearer de usuário que o POST; teste prova 401 nos dois.
- **Fallback global ligado por engano:** variável de reserva definida recusa a subida, nunca degrada em silêncio.
- **Token vazado em log ou auditoria:** só hash SHA-256 guardado, auditoria sem token, log de acesso desligado.
- **Escalada de escopo por argumento:** escopo vem do registro, argumento fora de conjunto fechado é recusado.
- **Token expirado ou revogado:** expiração por usuário e revogação imediata, teste cobre os dois.
- **DNS rebinding e origem cruzada:** Host conferido e Origin em lista fechada.
- **Corpo gigante ou tipo errado:** teto de 64 KiB e Content-Type conferido.
- **Baseline A57 a A64:** A57 entrada validada, A58 saída codificada, A59 segredo fora do código, A60 dependência auditada, A61 log sem dado pessoal, A62 erro sem vazamento, A63 limite de tamanho e taxa, A64 recuperação documentada.
- **Canário:** URL abaixo nunca acessada pelo projeto.

- **Canary token (A49) plantado em 31/12/2026:** https://5e0c357crdeeapx3291403zg0.canarytokens.com/

## Matriz de testes por camada (A65)

A matriz completa, camada por camada, mora em `docs/MATRIZ-TESTES.md`
e vale como evidência executável deste modelo: cada camada aplicável
tem comando real da suíte deste repositório, e camada sem superfície
está declarada como não aplicável com o motivo, nunca como lacuna
silenciosa. Resumo do que roda de verdade:

- Unidade e integração: `pytest -q` sobre `tests/`, com credenciais,
  ferramentas, HTTP, CLI e wrappers em `tests/test_credenciais.py`,
  `tests/test_tools.py`, `tests/test_http.py` e `tests/test_cli.py`.
- E2E do protocolo: cliente MCP real por stdio em
  `tests/test_e2e_mcp.py`, provando que rota sem token nunca executa
  ferramenta e que escopo insuficiente recebe recusa.
- Adversarial de IA Aplicada: `tests/test_adversarial.py` e
  `python scripts/ia_adversarial_check.py`, com fixtures de injeção
  em `tests/fixtures-adversarial-ia.json`.
- Cobertura com ratchet: `pytest -q --cov=credencial_do_operador_mcp`
  com `fail_under` medido em `pyproject.toml`; lint, tipos e SAST
  local com ruff, mypy e bandit declarados no mesmo arquivo.
- Fuzz e mutação: `fuzz/fuzz_validate.py` e
  `python scripts/mutation_check.py`, com workflows próprios.
- Interface da demonstração: axe, console silencioso, regressão
  visual em três viewports e orçamento de performance pelos scripts
  em `scripts/` e pelos testes de estados em
  `tests/test_estados_ui.py`, incluindo carregando, vazio e erro.
- Frescor do caso: `python scripts/check_frescor.py` reprova quando
  a validade de `data/caso.json` vence.

Não aplicável por superfície inexistente: firmware e HIL, sem
hardware; aplicativo mobile nativo, a demonstração é web responsiva;
pagamento, nada é cobrado; migração de banco, o registro de usuários
vive na configuração do operador e a auditoria não guarda token.
