import json
from vps_manager import config

def test_add_and_remove_server(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CONFIG_DIR", tmp_path)
    monkeypatch.setattr(config, "SERVERS_FILE", tmp_path / "servers.json")
    config.add_server("node1", "192.0.2.1", "ubuntu", 2222)
    data = json.loads((tmp_path / "servers.json").read_text())
    assert data["node1"]["port"] == 2222
    config.remove_server("node1")
    assert config.load_servers() == {}
