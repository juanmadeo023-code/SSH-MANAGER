from pathlib import Path
import json
import os

CONFIG_DIR = Path(os.environ.get("VPS_MANAGER_HOME", Path.home() / ".config" / "vps-manager"))
SERVERS_FILE = CONFIG_DIR / "servers.json"

def load_servers():
    if not SERVERS_FILE.exists():
        return {}
    try:
        data = json.loads(SERVERS_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}

def save_servers(servers):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    tmp = SERVERS_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(servers, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.chmod(0o600)
    tmp.replace(SERVERS_FILE)

def add_server(name, host, user, port=22, identity_file=""):
    servers = load_servers()
    if not name.strip() or not host.strip() or not user.strip():
        raise ValueError("Nombre, host y usuario son obligatorios.")
    if not 1 <= int(port) <= 65535:
        raise ValueError("Puerto SSH inválido.")
    servers[name] = {"host": host, "user": user, "port": int(port), "identity_file": identity_file}
    save_servers(servers)
    return servers

def remove_server(name):
    servers = load_servers()
    if name not in servers:
        raise KeyError(name)
    del servers[name]
    save_servers(servers)
    return servers
