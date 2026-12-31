"""Validacao de entrada das ferramentas, conjunto fechado."""

from __future__ import annotations

CHAVES_PUBLICAS = frozenset({"caso", "checklist", "recusas", "escopos"})
ACOES = frozenset({"consultar", "registrar", "simular"})
