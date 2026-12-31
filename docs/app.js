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
  elemento("tentar").addEventListener("click", function () {
    var quem = elemento("quem").value;
    var ferramenta = elemento("ferramenta").value;
    var usuario = usuarios[quem];
    var permitido = false; var motivo = "";
    if (!usuario) { motivo = quem === "expirado" ? "token expirado, 401" : "sem autenticação, 401, sem fallback global"; }
    else if (usuario.escopos.indexOf(escopoPorFerramenta[ferramenta]) < 0) { motivo = "escopo insuficiente, exige " + escopoPorFerramenta[ferramenta]; }
    else { permitido = true; motivo = "executou como " + usuario.id + ", nunca como operador"; }
    tentativas.unshift({ quem: quem, ferramenta: ferramenta, permitido: permitido, motivo: motivo });
    renderizar();
  });
  elemento("limpar").addEventListener("click", function () { tentativas = []; renderizar(); });
  renderizar();
})();
