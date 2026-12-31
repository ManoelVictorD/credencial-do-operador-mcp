"""Caso de referencia versionado, com fonte, data e validade.

Projeto exige Python >=3.12; importlib.resources e nativo.
"""

from __future__ import annotations

import json
from importlib import resources  # nosemgrep
from typing import Any


def carregar_caso() -> dict[str, Any]:
    texto = resources.files(__package__).joinpath("data/caso.json").read_text(encoding="utf-8")
    dados: dict[str, Any] = json.loads(texto)
    return dados


def valores_publicos() -> dict[str, Any]:
    caso = carregar_caso()
    return {
        "caso": caso["resumo"],
        "checklist": caso["checklist"],
        "recusas": caso["recusas"],
        "escopos": ["leitura", "execucao", "auditoria", "admin"],
    }
