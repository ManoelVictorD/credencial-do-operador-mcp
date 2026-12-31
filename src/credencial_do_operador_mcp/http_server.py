"""Streamable HTTP autenticado em toda rota de ferramenta, stdlib.

POST /mcp e GET /mcp (SSE) exigem Bearer de usuario registrado.
Sem token, token expirado ou escopo insuficiente: 401/403 e nenhuma
ferramenta executa. Nao existe credencial global de reserva.
"""

from __future__ import annotations

import ipaddress
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import urlsplit

from . import tools as t
from .credenciais import Registro

CORPO_MAXIMO = 65_536
PROTOCOLO = "2025-03-26"
FERRAMENTAS = [(nome, f"Exige escopo {escopo}.") for nome, escopo in t.ESCOPO_POR_FERRAMENTA.items()]


def _loopback(host: str) -> bool:
    if host in ("localhost", ""):
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


class ServidorHTTP(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True
    request_queue_size = 256

    def __init__(
        self,
        endereco: tuple[str, int],
        registro: Registro,
        origens: frozenset[str] = frozenset(),
        hosts: frozenset[str] = frozenset(),
    ) -> None:
        self.registro = registro
        self.origens = origens
        self.hosts = hosts
        super().__init__(endereco, _Manipulador)


def criar_servidor(
    host: str = "127.0.0.1",
    porta: int = 8765,
    registro: Registro | None = None,
    origens: frozenset[str] = frozenset(),
    hosts: frozenset[str] = frozenset(),
) -> ServidorHTTP:
    reg = registro if registro is not None else t.registro()
    return ServidorHTTP((host, porta), reg, origens=origens, hosts=hosts)


def servir(host: str, porta: int, origens: frozenset[str] = frozenset(), hosts: frozenset[str] = frozenset()) -> None:
    criar_servidor(host, porta, origens=origens, hosts=hosts).serve_forever()


class _Manipulador(BaseHTTPRequestHandler):
    server: ServidorHTTP
    protocol_version = "HTTP/1.1"

    def log_message(self, formato: str, *args: object) -> None:
        return

    def _enviar(self, status: int, corpo: dict[str, Any] | None, extras: dict[str, str] | None = None) -> None:
        dados = b"" if corpo is None else json.dumps(corpo, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(dados)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        for chave, valor in (extras or {}).items():
            self.send_header(chave, valor)
        self.end_headers()
        if dados:
            self.wfile.write(dados)

    def _erro_rpc(self, status: int, codigo: int, mensagem: str, id_rpc: object = None) -> None:
        self._enviar(status, {"jsonrpc": "2.0", "id": id_rpc, "error": {"code": codigo, "message": mensagem}})

    def _usuario(self) -> Any:
        return self.server.registro.autenticar(self.headers.get("Authorization"))

    def _origem_host_ok(self) -> bool:
        origem = self.headers.get("Origin", "")
        if origem and origem not in self.server.origens:
            return False
        host = (self.headers.get("Host", "") or "").split(":")[0].strip("[]").lower()
        return host in ("localhost", "127.0.0.1", "::1") or host in self.server.hosts or _loopback(host)

    def _exigir_usuario(self) -> Any | None:
        if not self._origem_host_ok():
            self._erro_rpc(403, -32003, "origem ou host nao permitido")
            return None
        usuario = self._usuario()
        if usuario is None:
            self._enviar(401, {"erro": "autenticacao de usuario necessaria"}, {"WWW-Authenticate": "Bearer"})
            return None
        return usuario

    def do_GET(self) -> None:
        caminho = urlsplit(self.path).path
        if caminho == "/healthz":
            self._enviar(200, {"ok": True, "servico": "credencial-do-operador-mcp"})
            return
        usuario = self._exigir_usuario()
        if usuario is None:
            return
        if caminho == "/mcp":
            # SSE autenticado: sem usuario nem abre o fluxo, que era o bypass.
            self._erro_rpc(405, -32000, "fluxo SSE autenticado reconhecido; use POST para chamar ferramenta")
        elif caminho == "/quem-sou":
            self._enviar(200, {"usuario": usuario.id, "escopos": sorted(usuario.escopos)})
        else:
            self._erro_rpc(404, -32601, "rota nao encontrada")

    def do_POST(self) -> None:
        caminho = urlsplit(self.path).path
        if caminho != "/mcp":
            self._erro_rpc(404, -32601, "rota nao encontrada")
            return
        usuario = self._exigir_usuario()
        if usuario is None:
            return
        if "application/json" not in (self.headers.get("Content-Type") or ""):
            self._erro_rpc(415, -32000, "Content-Type precisa ser application/json")
            return
        tamanho = int(self.headers.get("Content-Length") or 0)
        if tamanho <= 0 or tamanho > CORPO_MAXIMO:
            self._erro_rpc(413, -32000, "corpo fora do limite")
            return
        try:
            pedido = json.loads(self.rfile.read(tamanho).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            self._erro_rpc(400, -32700, "JSON invalido")
            return
        metodo = pedido.get("method")
        id_rpc = pedido.get("id")
        params = pedido.get("params") or {}
        if metodo == "initialize":
            resultado: dict[str, Any] = {
                "protocolVersion": PROTOCOLO,
                "serverInfo": {"name": "credencial-do-operador-mcp", "version": "1.0.0"},
                "capabilities": {"tools": {}},
                "usuario": usuario.id,
            }
        elif metodo == "ping":
            resultado = {}
        elif metodo == "tools/list":
            resultado = {
                "tools": [{"name": n, "description": d, "inputSchema": {"type": "object"}} for n, d in FERRAMENTAS]
            }
        elif metodo == "tools/call":
            nome = params.get("name")
            args = params.get("arguments") or {}
            texto = self._chamar(nome, args, usuario)
            resultado = {"content": [{"type": "text", "text": texto}], "isError": '"ok": false' in texto}
        else:
            self._erro_rpc(400, -32601, "metodo nao suportado", id_rpc)
            return
        self._enviar(200, {"jsonrpc": "2.0", "id": id_rpc, "result": resultado})

    def _chamar(self, nome: object, args: dict[str, Any], usuario: Any) -> str:
        if nome == "quem_sou":
            return t.quem_sou(usuario)
        if nome == "listar_escopos":
            return t.listar_escopos(usuario)
        if nome == "consultar_valor_publico":
            return t.consultar_valor_publico(usuario, str(args.get("chave", "")))
        if nome == "explicar_caso":
            return t.explicar_caso(usuario)
        if nome == "executar_como_usuario":
            return t.executar_como_usuario(usuario, str(args.get("acao", "")), str(args.get("alvo", "")))
        if nome == "consultar_auditoria":
            return t.consultar_auditoria(usuario, int(args.get("limite", 20)))
        if nome == "verificar_configuracao":
            return t.verificar_configuracao(usuario)
        return json.dumps({"ok": False, "erro": "ferramenta desconhecida"}, ensure_ascii=False)
