import pytest
from pathlib import Path


@pytest.fixture
def tmp_chroma_dir(tmp_path):
    return tmp_path / "chroma"