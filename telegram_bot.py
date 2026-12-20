"""Bot opcional de Telegram. Solo admins autorizados y chats privados."""
import json
import os
import time
import urllib.parse
import urllib.request

from .config import load_servers
from .operations import get_status, list_ports, change_port

def _api(token, method, payload=None, timeout=35):
    url = f"https://api.telegram.org/bot{token}/{method}"
    data = urllib.parse.urlencode(payload or {}).encode()
    with urllib.request.urlopen(url, data=data, timeout=timeout) as response:
        return json.loads(response.read().decode())

def _send(token, chat_id, text):
    _api(token, "sendMessage", {"chat_id": chat_id, "text": text})

def _authorized(message, admins):
    user = message.get("from", {})
    chat = message.get("chat", {})
    return str(user.get("id")) in admins and chat.get("type") == "private"

def handle_message(token, message, admins):
    if not _authorized(message, admins):
        return
    text = (message.get("text") or "").strip()
    chat_id = message["chat"]["id"]
    parts = text.split()
    if not parts:
        return
    command = parts[0].split("@")[0].lower()
    servers = load_servers()
    if command == "/help":
        _send(token, chat_id, "VPS Manager Pro\\n/servers\\n/status ALIAS\\n/ports ALIAS\\n/openport ALIAS PUERTO tcp|udp\\n/closeport ALIAS PUERTO tcp|udp\\nPara cambios de firewall responde CONFIRM en el mismo comando: añade CONFIRM al final.")
    elif command == "/servers":
        body = "\\n".join(f"{n}: {s['host']}:{s.get('port',22)}" for n, s in servers.items()) or "No hay VPS configurados."
        _send(token, chat_id, body)
    elif command in ("/status", "/ports") and len(parts) == 2:
        name = parts[1]
        if name not in servers:
            _send(token, chat_id, "Alias no encontrado."); return
        result = get_status(servers[name]) if command == "/status" else list_ports(servers[name])
        _send(token, chat_id, (result.stdout or result.stderr or "Sin salida")[:3800])
    elif command in ("/openport", "/closeport") and len(parts) == 5:
        _, name, port, proto, confirm = parts
        if name not in servers:
            _send(token, chat_id, "Alias no encontrado."); return
        if confirm != "CONFIRM":
            _send(token, chat_id, "Cambio cancelado. Repite el comando terminando en CONFIRM."); return
        action = "allow" if command == "/openport" else "deny"
        result = change_port(servers[name], port, proto, action, "ufw")
        _send(token, chat_id, (result.stdout or result.stderr or "Operación enviada.")[:3500])
    else:
        _send(token, chat_id, "Comando no reconocido. Usa /help.")

def main():
    token = os.environ.get("VPS_MANAGER_TELEGRAM_TOKEN", "").strip()
    admins = {x.strip() for x in os.environ.get("VPS_MANAGER_TELEGRAM_ADMINS", "").split(",") if x.strip()}
    if not token or not admins:
        raise SystemExit("Configura VPS_MANAGER_TELEGRAM_TOKEN y VPS_MANAGER_TELEGRAM_ADMINS.")
    offset = None
    print("Bot de VPS Manager activo. Ctrl+C para detener.")
    while True:
        try:
            payload = {"timeout": 25}
            if offset is not None:
                payload["offset"] = offset
            updates = _api(token, "getUpdates", payload, timeout=35).get("result", [])
            for update in updates:
                offset = update["update_id"] + 1
                message = update.get("message")
                if message:
                    try:
                        handle_message(token, message, admins)
                    except Exception as exc:
                        print(f"Error procesando actualización: {exc}")
        except KeyboardInterrupt:
            break
        except Exception as exc:
            print(f"Error de conexión: {exc}")
            time.sleep(5)

if __name__ == "__main__":
    main()
