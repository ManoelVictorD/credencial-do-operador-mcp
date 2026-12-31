"""Auditoria de tentativas: quem, ferramenta, resultado. Nunca o token."""

from __future__ import annotations

import hashlib
import threading
import time
from collections import deque
from typing import Any

_eventos: deque[dict[str, Any]] = deque(maxlen=500)
_lock = threading.Lock()


def registrar(*, permitido: bool, ferramenta: str, motivo: str, usuario: str | None = None) -> None:
    with _lock:
        _eventos.append(
            {
                "quando": int(time.time()),
                "permitido": permitido,
                "ferramenta": ferramenta,
                "motivo": motivo,
                "usuario": usuario,
                "usuario_hash": hashlib.sha256((usuario or "anonimo").encode()).hexdigest()[:12],
            }
        )


def listar(limite: int = 20) -> list[dict[str, Any]]:
    limite = max(1, min(200, int(limite)))
    with _lock:
        return list(_eventos)[-limite:]


def limpar() -> None:
    with _lock:
        _eventos.clear()
