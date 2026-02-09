import os

import pytest


def pytest_configure(config):
    config.addinivalue_line(
        "markers",
        "integration: tests que dependem de serviços externos (MinIO/LLM/DB).",
    )


@pytest.fixture(autouse=True)
def _isolate_env(monkeypatch, tmp_path):
    """Defaults seguros para rodar offline.

    - Evita escrita fora do diretório temporário.
    - Não define chaves reais; unit tests devem mockar bordas.
    """
    monkeypatch.setenv("DOWNLOAD_OUTPUT_DIR", str(tmp_path))

    # Garantir que imports do LLM não falhem se algum teste setar/reload.
    monkeypatch.setenv("LLM_API_KEY", os.getenv("LLM_API_KEY", "DUMMY"))
    monkeypatch.setenv("LLM_MODEL", os.getenv("LLM_MODEL", "DUMMY"))

    yield
