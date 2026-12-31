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
