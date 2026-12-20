import argparse
from .config import load_servers, add_server, remove_server
from .operations import get_status, list_ports, firewall_status, change_port, service_action, update_system
from .ui import clear, header, menu, ask, show_result, paint, GREEN, YELLOW

def choose_server():
    servers = load_servers()
    if not servers:
        print("No hay VPS guardados. Añade uno desde Gestión de servidores.")
        return None, None
    names = list(servers)
    for i, name in enumerate(names, 1):
        s = servers[name]
        print(f"  {paint(f'[{i}]', GREEN)} {name} — {s['user']}@{s['host']}:{s.get('port',22)}")
    raw = ask("Selecciona VPS (número): ")
    try:
        idx = int(raw) - 1
        return names[idx], servers[names[idx]]
    except (ValueError, IndexError):
        print("Selección inválida.")
        return None, None

def server_management():
    while True:
        menu("GESTIÓN DE SERVIDORES", [("1", "Añadir VPS"), ("2", "Listar VPS"), ("3", "Eliminar VPS")])
        op = ask("Opción: ")
        if op == "0": return
        if op == "1":
            name = ask("Alias/nombre: ")
            host = ask("IP o dominio: ")
            user = ask("Usuario SSH: ")
            port = ask("Puerto SSH [22]: ") or "22"
            key = ask("Ruta de clave privada (opcional): ")
            try:
                add_server(name, host, user, port, key)
                print(paint("VPS guardado.", GREEN))
            except Exception as e: print(paint(str(e), YELLOW))
        elif op == "2":
            for n, s in load_servers().items():
                print(f"- {n}: {s['user']}@{s['host']}:{s.get('port',22)}")
        elif op == "3":
            name = ask("Alias a eliminar: ")
            try: remove_server(name); print("VPS eliminado.")
            except KeyError: print("No existe ese alias.")

def server_tools():
    name, server = choose_server()
    if not server: return
    while True:
        menu(f"OPERACIONES • {name}", [
            ("1", "Estado del VPS (CPU no incluido, RAM/disco/uptime)"),
            ("2", "Puertos en escucha"),
            ("3", "Estado del firewall"),
            ("4", "Abrir puerto TCP/UDP"),
            ("5", "Bloquear puerto TCP/UDP"),
            ("6", "Servicio systemd"),
            ("7", "Actualizar paquetes APT"),
        ])
        op = ask("Opción: ")
        if op == "0": return
        try:
            if op == "1": result = get_status(server)
            elif op == "2": result = list_ports(server)
            elif op == "3": result = firewall_status(server)
            elif op in ("4", "5"):
                port = ask("Puerto: ")
                proto = ask("Protocolo [tcp/udp]: ").lower() or "tcp"
                backend = ask("Firewall [ufw/iptables]: ").lower() or "ufw"
                action = "allow" if op == "4" else "deny"
                confirm = ask(f"Escribe CONFIRM para {action} {port}/{proto}: ")
                if confirm != "CONFIRM":
                    print("Cancelado."); continue
                result = change_port(server, port, proto, action, backend)
            elif op == "6":
                service = ask("Nombre del servicio: ")
                action = ask("Acción [status/start/stop/restart]: ").lower()
                if action in ("stop", "restart") and ask("Escribe CONFIRM para continuar: ") != "CONFIRM":
                    print("Cancelado."); continue
                result = service_action(server, service, action)
            elif op == "7":
                if ask("Actualizar puede reiniciar servicios. Escribe CONFIRM: ") != "CONFIRM":
                    print("Cancelado."); continue
                result = update_system(server)
            else:
                print("Opción inválida."); continue
            show_result(result)
        except Exception as e:
            print(paint(f"Error: {e}", YELLOW))
        input("\\nEnter para continuar...")

def main():
    parser = argparse.ArgumentParser(description="VPS Manager Pro")
    parser.add_argument("command", nargs="?", choices=["menu", "servers"], default="menu")
    args = parser.parse_args()
    if args.command == "servers":
        for n, s in load_servers().items(): print(f"{n}: {s['user']}@{s['host']}:{s.get('port',22)}")
        return
    while True:
        clear(); header()
        menu("PANEL PRINCIPAL", [
            ("1", "Gestión de servidores"),
            ("2", "Administrar VPS por SSH"),
            ("3", "Ayuda / requisitos"),
        ])
        op = ask("Selecciona una opción: ")
        if op == "0": print(paint("Hasta pronto.", GREEN)); break
        elif op == "1": server_management()
        elif op == "2": server_tools()
        elif op == "3":
            print("Requiere Python 3.10+, OpenSSH client y acceso SSH por clave o agente.")
            print("En los VPS: sudo para UFW/iptables/systemctl/apt. Configura sudo sin contraseña solo para comandos necesarios.")
            print("Colores: verde y amarillo. Desactivar colores: NO_COLOR=1.")
            input("Enter para volver...")
        else: print("Opción inválida.")
if __name__ == "__main__": main()
