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
