"""Ferramentas: toda execucao exige usuario autenticado e escopo."""

from __future__ import annotations

import json
from typing import Any

from . import auditoria, rate_limit
from .caso import carregar_caso, valores_publicos
from .credenciais import Registro, Usuario, registro_de_ambiente
from .sanitize import texto_seguro
from .validation import ACOES, CHAVES_PUBLICAS

_registro = Registro()
ESCOPO_POR_FERRAMENTA = {
    "quem_sou": "leitura",
    "listar_escopos": "leitura",
    "consultar_valor_publico": "leitura",
    "explicar_caso": "leitura",
    "executar_como_usuario": "execucao",
    "consultar_auditoria": "auditoria",
    "verificar_configuracao": "admin",
}


def configurar_registro(registro: Registro | None = None) -> Registro:
    global _registro
    _registro = registro if registro is not None else Registro()
    return _registro


def configurar_de_ambiente(ambiente: dict[str, str]) -> Registro:
    return configurar_registro(registro_de_ambiente(ambiente))


def registro() -> Registro:
    return _registro


def _resposta(ferramenta: str, dados: dict[str, Any]) -> str:
    return json.dumps({"ferramenta": ferramenta, "ok": True, **dados}, ensure_ascii=False, sort_keys=True)


def _erro(ferramenta: str, mensagem: str) -> str:
    return json.dumps({"ferramenta": ferramenta, "ok": False, "erro": mensagem}, ensure_ascii=False, sort_keys=True)


def autorizar(ferramenta: str, usuario: Usuario | None) -> str | None:
    """None libera; texto e o erro. Anonimo nunca executa ferramenta."""
    if usuario is None:
        auditoria.registrar(permitido=False, ferramenta=ferramenta, motivo="sem autenticacao")
        return _erro(ferramenta, "autenticacao de usuario necessaria: nao existe credencial global de reserva")
    escopo = ESCOPO_POR_FERRAMENTA.get(ferramenta)
    if escopo is None or escopo not in usuario.escopos:
        auditoria.registrar(permitido=False, ferramenta=ferramenta, motivo="escopo insuficiente", usuario=usuario.id)
        return _erro(ferramenta, f"escopo insuficiente: esta ferramenta exige {escopo}")
    if not rate_limit.permitir(f"{usuario.id}:{ferramenta}"):
        return _erro(ferramenta, "limite de chamadas por minuto atingido")
    auditoria.registrar(permitido=True, ferramenta=ferramenta, motivo="autorizado", usuario=usuario.id)
    return None


def quem_sou(usuario: Usuario | None) -> str:
    if (erro := autorizar("quem_sou", usuario)) is not None:
        return erro
    assert usuario is not None
    return _resposta("quem_sou", {"usuario": usuario.id, "escopos": sorted(usuario.escopos)})


def listar_escopos(usuario: Usuario | None) -> str:
    if (erro := autorizar("listar_escopos", usuario)) is not None:
        return erro
    return _resposta("listar_escopos", {"escopos_por_ferramenta": ESCOPO_POR_FERRAMENTA})


def consultar_valor_publico(usuario: Usuario | None, chave: str) -> str:
    if (erro := autorizar("consultar_valor_publico", usuario)) is not None:
        return erro
    if chave not in CHAVES_PUBLICAS:
        return _erro("consultar_valor_publico", "chave fora do conjunto fechado")
    return _resposta("consultar_valor_publico", {"chave": chave, "valor": valores_publicos()[chave]})


def explicar_caso(usuario: Usuario | None) -> str:
    if (erro := autorizar("explicar_caso", usuario)) is not None:
        return erro
    return _resposta("explicar_caso", {"caso": carregar_caso()})


def executar_como_usuario(usuario: Usuario | None, acao: str, alvo: str = "") -> str:
    """Acao simulada e auditada em nome do usuario, nunca do operador."""
    if (erro := autorizar("executar_como_usuario", usuario)) is not None:
        return erro
    assert usuario is not None
    if acao not in ACOES:
        return _erro("executar_como_usuario", "acao fora do conjunto fechado")
    return _resposta(
        "executar_como_usuario",
        {
            "executado_como": usuario.id,
            "acao": acao,
            "alvo": texto_seguro(alvo),
            "credencial_do_operador_usada": False,
        },
    )


def consultar_auditoria(usuario: Usuario | None, limite: int = 20) -> str:
    if (erro := autorizar("consultar_auditoria", usuario)) is not None:
        return erro
    return _resposta("consultar_auditoria", {"eventos": auditoria.listar(limite)})


def verificar_configuracao(usuario: Usuario | None) -> str:
    if (erro := autorizar("verificar_configuracao", usuario)) is not None:
        return erro
    return _resposta(
        "verificar_configuracao",
        {
            "fallback_global": "recusado na subida",
            "usuarios_registrados": _registro.usuarios(),
            "anonimo_executa_ferramenta": False,
        },
    )
