"""Limite simples por ferramenta e usuario, janela de um minuto."""

from __future__ import annotations

import threading
import time
from collections import defaultdict, deque

_janelas: dict[str, deque[float]] = defaultdict(deque)
_lock = threading.Lock()
LIMITE = 120


def permitir(chave: str, agora: float | None = None) -> bool:
    momento = time.time() if agora is None else agora
    with _lock:
        fila = _janelas[chave]
        while fila and fila[0] < momento - 60:
            fila.popleft()
        if len(fila) >= LIMITE:
            return False
        fila.append(momento)
        return True


def limpar() -> None:
    with _lock:
        _janelas.clear()
