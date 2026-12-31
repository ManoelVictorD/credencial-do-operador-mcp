# credencial-do-operador-mcp

Servidor MCP que **recusa credencial global de reserva**: toda ferramenta exige token de usuário com escopo, em HTTP, SSE e stdio. Rota sem autenticação nunca executa ferramenta, e a auditoria prova cada tentativa negada sem guardar token.

![Chaveiro de tentativas](docs/screenshots/desktop.png)

## A dor

Em 15/12/2026 o NVD publicou 36 CVEs do mcp-atlassian. A pior, nota 10,0, era bypass de autenticação SSE que executava ferramenta com a credencial do operador quando o fallback global estava ligado (Permit.io, 20/12/2026). O desenho perigoso é o reserva silencioso: quem chega sem identidade herda a do dono.

## Como este servidor responde

- Token por usuário, guardado só como hash SHA-256, comparação em tempo constante, expiração e revogação por usuário.
- Variável de fallback global definida faz o servidor **recusar subir**, com erro nomeando a variável.
- Escopo por ferramenta em conjunto fechado: leitura, execução, auditoria, admin.
- HTTP e SSE autenticados na porta: 401 sem token, 403 com escopo insuficiente, nenhuma ferramenta roda.
- Auditoria de permitido e negado, sem token e sem identificador em claro além do id do usuário.
- Caso versionado com fonte, data, validade e o que a fonte não publica como null.

Demo: https://manoelvictord.github.io/credencial-do-operador-mcp/

## Como rodar

```bash
export CREDENCIAL_USUARIOS_JSON='[{"id":"ana","token":"troque-por-um-token-longo","escopos":["leitura","execucao"]}]'
credencial-do-operador-mcp --transporte http --porta 8765
curl -H "Authorization: Bearer troque-por-um-token-longo" http://127.0.0.1:8765/quem-sou
```

- **Canary token (A49) plantado em 31/12/2026:** https://5e0c357crdeeapx3291403zg0.canarytokens.com/

Licença MIT. Autor: Manoel Victor Duarte.
