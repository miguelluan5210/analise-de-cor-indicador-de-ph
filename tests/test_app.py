from pathlib import Path

import pytest

AppTest = pytest.importorskip("streamlit.testing.v1").AppTest

APP = Path(__file__).resolve().parents[1] / "app.py"


def test_app_abre_na_tela_inicial():
    at = AppTest.from_file(str(APP)).run(timeout=30)
    assert not at.exception
    assert [b.label for b in at.button] == ["Iniciar medição"]


def test_botao_leva_pra_camera():
    at = AppTest.from_file(str(APP)).run(timeout=30)
    at.button[0].click().run(timeout=30)
    assert not at.exception
    assert at.session_state.etapa == "camera"
