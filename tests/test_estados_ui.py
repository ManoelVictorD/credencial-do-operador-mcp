"""Estados da interface: vazio, permitido, negado e registro."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
HTML = (RAIZ / "docs" / "index.html").read_text(encoding="utf-8")
JS = (RAIZ / "docs" / "app.js").read_text(encoding="utf-8")
CSS = (RAIZ / "docs" / "styles.css").read_text(encoding="utf-8")


def test_estado_vazio_e_registro():
    assert "Nenhuma tentativa ainda" in HTML or 'id="vazio"' in HTML
    assert 'id="registro"' in HTML
    assert 'aria-live="polite"' in HTML


def test_estados_permitido_e_negado():
    assert "PERMITIDO" in JS and "NEGADO" in JS
    assert "nunca como operador" in JS


def test_controles_do_simulador():
    for trecho in ["quem", "ferramenta", "tentar", "limpar", "resumo"]:
        assert f'id="{trecho}"' in HTML


def test_foco_e_movimento_reduzido():
    assert ":focus-visible" in CSS
    assert "prefers-reduced-motion" in CSS
    assert "@media (max-width: 40rem)" in CSS


def test_idioma_e_titulo():
    assert 'lang="pt-BR"' in HTML
    assert "sem credencial global de reserva" in HTML


def test_estado_carregando_com_esqueleto_e_aria_busy():
    assert 'id="carregando"' in HTML
    assert 'aria-busy="true"' in HTML
    assert "carregando-esqueleto" in HTML
    assert "Chamando a ferramenta e conferindo o escopo do token" in HTML
    assert "carregando.hidden = false" in JS
    assert 'setAttribute("aria-busy", "true")' in JS
    assert "botao.disabled = true" in JS
    assert ".carregando-barra" in CSS
    assert "prefers-reduced-motion" in CSS


def test_estado_erro_com_recuperacao_e_vazio_com_proxima_acao():
    assert 'id="erro"' in HTML and 'role="alert"' in HTML
    assert "Nada executou: confira quem chama e a ferramenta, e tente de novo" in JS
    assert "erro.hidden = false" in JS
    assert "escolha Ana e uma ferramenta" in HTML
