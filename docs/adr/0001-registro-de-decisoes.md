# ADR 0001: chamada com teto e prazo por construção

Contexto: confiar no padrão da biblioteca é a falha do caso 36 CVEs do mcp-atlassian. Sem teto e sem expiração, chamada abandonada acumula até esgotar recurso. Despejar sem critério derruba quem está usando.

Decisão: registro único com teto global e por cliente, expiração por ociosidade, vida máxima absoluta e política declarada de recusa ou despejo auditado da mais ociosa. Sessão em memória, relógio injetável, trava sob concorrência, erro genérico e auditoria sem identificador em claro.

Consequência: acima do teto o cliente recebe 429 e tenta depois, ou perde a chamada mais ociosa com registro. Em troca, o limite é provado em carga no CI e nenhuma chamada fica retida até reiniciar.
