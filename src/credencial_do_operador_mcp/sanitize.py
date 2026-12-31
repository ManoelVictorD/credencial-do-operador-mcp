"""Saneamento de texto que volta para o cliente."""

from __future__ import annotations

import re


def texto_seguro(valor: object, maximo: int = 200) -> str:
    texto = str(valor or "")
    texto = re.sub(r"[\x00-\x1f\x7f]", "", texto).strip()
    return texto[:maximo]
