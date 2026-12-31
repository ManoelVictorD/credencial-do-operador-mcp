"""Entrada de linha de comando: HTTP autenticado por padrão, stdio opcional."""

from __future__ import annotations

import argparse
import ipaddress
import os
import sys

from .server import run_http, run_stdio


def _eh_loopback(host: str) -> bool:
    if host in ("localhost", ""):
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def main(argv: list[str] | None = None) -> int:
    analisador = argparse.ArgumentParser(
        prog="credencial-do-operador-mcp",
        description="Servidor MCP sem credencial global de reserva: token por usuário com escopo em todo transporte.",
    )
    analisador.add_argument("--transporte", choices=["http", "stdio"], default="http")
    analisador.add_argument("--host", default="127.0.0.1", help="endereço de escuta")
    analisador.add_argument("--porta", type=int, default=8765)
    argumentos = analisador.parse_args(argv)
    if not 1 <= argumentos.porta <= 65_535:
        print("erro de configuração: porta fora de 1 a 65535", file=sys.stderr)
        return 2
    if argumentos.transporte == "http" and not _eh_loopback(argumentos.host):
        if not os.environ.get("CREDENCIAL_USUARIOS_JSON", "").strip():
            print(
                "erro de configuração: host fora de loopback exige token de usuário "
                "em CREDENCIAL_USUARIOS_JSON; sem token o servidor não sobe",
                file=sys.stderr,
            )
            return 2
    try:
        if argumentos.transporte == "stdio":
            run_stdio()
        else:
            run_http(argumentos.host, argumentos.porta)
    except (ValueError, OSError) as erro:
        print(f"erro de configuração: {erro}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
