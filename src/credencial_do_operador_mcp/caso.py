"""Caso de referencia versionado, com fonte, data e validade.

O arquivo do caso mora dentro do pacote, em ``data/caso.json``, e e
lido pelo caminho do proprio modulo. O projeto exige Python >=3.12
(``requires-python`` no ``pyproject.toml``) e a instalacao e por
arquivos reais do setuptools, entao o caminho do modulo resolve o
dado sem depender de recurso de pacote nem de compatibilidade com
Python antigo.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

_ARQUIVO_CASO = Path(__file__).resolve().parent / "data" / "caso.json"


def carregar_caso() -> dict[str, Any]:
    texto = _ARQUIVO_CASO.read_text(encoding="utf-8")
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
