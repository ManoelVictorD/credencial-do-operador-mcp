// app.js - chaveiro de tentativas, mesmas regras do servidor.
(function () {
  "use strict";
  var usuarios = {
    anonimo: null,
    ana: { id: "ana", escopos: ["leitura", "execucao"] },
    bia: { id: "bia", escopos: ["leitura", "auditoria", "admin"] },
    expirado: null
  };
  var escopoPorFerramenta = { quem_sou: "leitura", executar_como_usuario: "execucao", consultar_auditoria: "auditoria", verificar_configuracao: "admin" };
  var tentativas = [];
  function elemento(id) { return document.getElementById(id); }
  function renderizar() {
    var lista = elemento("registro");
    lista.replaceChildren();
    tentativas.forEach(function (t) {
      var li = document.createElement("li");
      li.className = t.permitido ? "permitido" : "negado";
      li.textContent = (t.permitido ? "PERMITIDO " : "NEGADO ") + t.quem + " -> " + t.ferramenta + ": " + t.motivo;
      lista.append(li);
    });
    elemento("vazio").hidden = tentativas.length > 0;
    var negadas = tentativas.filter(function (t) { return !t.permitido; }).length;
    elemento("resumo").textContent = tentativas.length
      ? tentativas.length + " tentativa(s), " + negadas + " negada(s). Anônimo executou ferramenta: nunca."
      : "";
  }
  function decidir(quem, ferramenta) {
    var usuario = usuarios[quem];
    var escopo = escopoPorFerramenta[ferramenta];
    if (!escopo) throw new Error("ferramenta desconhecida: " + ferramenta);
    if (!usuario) return { permitido: false, motivo: quem === "expirado" ? "token expirado, 401" : "sem autenticação, 401, sem fallback global" };
    if (usuario.escopos.indexOf(escopo) < 0) return { permitido: false, motivo: "escopo insuficiente, exige " + escopo };
    return { permitido: true, motivo: "executou como " + usuario.id + ", nunca como operador" };
  }
  elemento("tentar").addEventListener("click", function () {
    var quem = elemento("quem").value;
    var ferramenta = elemento("ferramenta").value;
    var botao = elemento("tentar");
    var carregando = elemento("carregando");
    var erro = elemento("erro");
    erro.hidden = true;
    carregando.hidden = false;
    elemento("registro").setAttribute("aria-busy", "true");
    botao.disabled = true;
    // A chamada simulada espera como uma chamada MCP de verdade, para o
    // estado carregando ser o da espera, nao um enfeite instantaneo.
    window.setTimeout(function () {
      try {
        var decisao = decidir(quem, ferramenta);
        tentativas.unshift({ quem: quem, ferramenta: ferramenta, permitido: decisao.permitido, motivo: decisao.motivo });
        renderizar();
      } catch (falha) {
        erro.textContent = "A chamada falhou antes da decisão (" + falha.message + "). Nada executou: confira quem chama e a ferramenta, e tente de novo.";
        erro.hidden = false;
      } finally {
        carregando.hidden = true;
        elemento("registro").removeAttribute("aria-busy");
        botao.disabled = false;
      }
    }, 350);
  });
  elemento("limpar").addEventListener("click", function () { tentativas = []; renderizar(); });
  renderizar();
})();
