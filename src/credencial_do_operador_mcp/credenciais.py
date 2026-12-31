"""Registro de credenciais por usuario: token nunca guardado em claro.

A dor de origem: 36 CVEs do mcp-atlassian publicados no NVD em
15/12/2026, a pior com nota 10,0 por bypass de autenticacao SSE que
executava ferramenta com a credencial do operador quando o fallback
global estava ligado (Permit.io, 20/12/2026). Aqui nao existe
fallback global: sem token de usuario valido, nenhuma ferramenta
executa, em nenhum transporte.
"""

from __future__ import annotations

import hashlib
import hmac
import os
import threading
import time
from dataclasses import dataclass, field

ESCOPOS = frozenset({"leitura", "execucao", "auditoria", "admin"})
VARIAVEIS_FALLBACK = ("CREDENCIAL_GLOBAL", "MCP_FALLBACK_TOKEN", "OPERADOR_TOKEN", "GLOBAL_TOKEN")


class ConfiguracaoRecusada(ValueError):
    """Configuracao insegura recusada na subida, nunca degradada."""


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class Usuario:
    id: str
    escopos: frozenset[str]
    expira_em: float | None = None


@dataclass
class Registro:
    _por_hash: dict[str, Usuario] = field(default_factory=dict)
    _lock: threading.Lock = field(default_factory=threading.Lock)

    def registrar(self, usuario_id: str, token: str, escopos: set[str], expira_em: float | None = None) -> None:
        if not usuario_id or len(usuario_id) > 80:
            raise ConfiguracaoRecusada("id de usuario invalido")
        if not token or len(token) < 16:
            raise ConfiguracaoRecusada("token de usuario precisa de pelo menos 16 caracteres")
        if not escopos or not escopos.issubset(ESCOPOS):
            raise ConfiguracaoRecusada(f"escopos fora do conjunto fechado: {sorted(escopos - ESCOPOS)}")
        with self._lock:
            self._por_hash[hash_token(token)] = Usuario(usuario_id, frozenset(escopos), expira_em)

    def autenticar(self, cabecalho: str | None, agora: float | None = None) -> Usuario | None:
        """Bearer de usuario ou nada. Comparacao em tempo constante."""
        if not cabecalho or not cabecalho.startswith("Bearer "):
            return None
        token = cabecalho[7:].strip()
        if not token:
            return None
        apresentado = hash_token(token)
        encontrado: Usuario | None = None
        with self._lock:
            itens = list(self._por_hash.items())
        for guardado, usuario in itens:
            if hmac.compare_digest(apresentado, guardado):
                encontrado = usuario
        if encontrado is None:
            return None
        momento = time.time() if agora is None else agora
        if encontrado.expira_em is not None and momento > encontrado.expira_em:
            return None
        return encontrado

    def revogar(self, usuario_id: str) -> int:
        with self._lock:
            chaves = [h for h, u in self._por_hash.items() if u.id == usuario_id]
            for h in chaves:
                del self._por_hash[h]
        return len(chaves)

    def usuarios(self) -> list[dict[str, object]]:
        with self._lock:
            return [
                {"id": u.id, "escopos": sorted(u.escopos), "expira": u.expira_em is not None}
                for u in sorted(self._por_hash.values(), key=lambda x: x.id)
            ]


def recusar_fallback_global(ambiente: dict[str, str]) -> None:
    for nome in VARIAVEIS_FALLBACK:
        if ambiente.get(nome):
            raise ConfiguracaoRecusada(
                f"{nome} definida: credencial global de reserva e recusada por desenho. "
                "Registre um token por usuario em CREDENCIAL_USUARIOS_JSON."
            )


def registro_de_ambiente(ambiente: dict[str, str]) -> Registro:
    """CREDENCIAL_USUARIOS_JSON: lista de {id, token, escopos, expira_em?}."""
    recusar_fallback_global(ambiente)
    bruto = ambiente.get("CREDENCIAL_USUARIOS_JSON", "").strip()
    registro = Registro()
    if not bruto:
        return registro
    import json

    try:
        lista = json.loads(bruto)
    except json.JSONDecodeError as erro:
        raise ConfiguracaoRecusada("CREDENCIAL_USUARIOS_JSON nao e JSON valido") from erro
    if not isinstance(lista, list):
        raise ConfiguracaoRecusada("CREDENCIAL_USUARIOS_JSON precisa ser lista")
    for item in lista:
        if not isinstance(item, dict):
            raise ConfiguracaoRecusada("cada usuario precisa ser objeto")
        registro.registrar(
            str(item.get("id", "")), str(item.get("token", "")), set(item.get("escopos") or []), item.get("expira_em")
        )
    return registro


def ambiente_atual() -> dict[str, str]:
    return dict(os.environ)
