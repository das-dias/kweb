import json
from pathlib import Path

import klayout.db as kdb
import pytest
from fastapi.testclient import TestClient

from kweb.browser import get_app


@pytest.fixture
def client(tmp_path: Path) -> TestClient:
    layout = kdb.Layout()
    top = layout.create_cell("top")
    top.shapes(layout.layer(1, 0)).insert(kdb.Box(0, 0, 1000, 1000))
    layout.write(str(tmp_path / "a.gds"))
    return TestClient(get_app(fileslocation=tmp_path))


def test_file_browser(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert "a.gds" in response.text


def test_view(client: TestClient) -> None:
    response = client.get("/view", params={"file": "a.gds"})
    assert response.status_code == 200
    assert "ws://" in response.text


def test_websocket(client: TestClient) -> None:
    with client.websocket_connect("/ws?file=a.gds") as ws:
        assert "msg" in json.loads(ws.receive_text())
