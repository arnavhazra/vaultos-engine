import importlib
import pkgutil

import pytest

import app


def app_modules() -> list[str]:
    return [
        app.__name__,
        *(module.name for module in pkgutil.walk_packages(app.__path__, app.__name__ + ".")),
    ]


@pytest.mark.parametrize("module_name", app_modules())
def test_app_modules_import(module_name: str) -> None:
    if module_name == "app.ingestion.pdf_processor":
        pytest.skip("V2: needs requirements-v2.txt (docling)")

    importlib.import_module(module_name)
