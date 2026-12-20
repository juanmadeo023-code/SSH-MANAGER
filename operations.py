from .ssh import run, shell_quote

def get_status(server):
    cmd = "printf 'HOST='; hostname; printf '\\nUPTIME='; uptime -p 2>/dev/null || uptime; " \
          "printf '\\nDISK='; df -h / | awk 'NR==2 {print $5 \" usado de \" $2}'; " \
          "printf '\\nRAM='; free -h | awk '/Mem:/ {print $3 \" usado de \" $2}'"
    return run(server, cmd)

def list_ports(server):
    return run(server, "if command -v ss >/dev/null 2>&1; then ss -tuln; else netstat -tuln; fi")

def firewall_status(server):
    cmd = "if command -v ufw >/dev/null 2>&1; then sudo -n ufw status verbose; " \
          "else sudo -n iptables -S; fi"
    return run(server, cmd)

def change_port(server, port, protocol, action, backend="ufw"):
    port = int(port)
    protocol = protocol.lower()
    if not 1 <= port <= 65535 or protocol not in ("tcp", "udp"):
        raise ValueError("Puerto o protocolo inválido.")
    if action not in ("allow", "deny"):
        raise ValueError("Acción inválida.")
    if backend == "ufw":
        cmd = f"sudo -n ufw {action} {port}/{protocol}"
    elif backend == "iptables":
        flag = "-A" if action == "allow" else "-D"
        # Regla explícita IPv4; para persistencia configurar iptables-persistent en el VPS.
        cmd = f"sudo -n iptables {flag} INPUT -p {protocol} --dport {port} -j ACCEPT"
        if action == "deny":
            cmd = f"sudo -n iptables -I INPUT 1 -p {protocol} --dport {port} -j DROP"
    else:
        raise ValueError("Backend debe ser ufw o iptables.")
    return run(server, cmd)

def service_action(server, service, action):
    if not service.replace("-", "").replace("_", "").isalnum():
        raise ValueError("Nombre de servicio inválido.")
    if action not in ("status", "start", "stop", "restart"):
        raise ValueError("Acción no permitida.")
    return run(server, f"sudo -n systemctl {action} {shell_quote(service)}")

def update_system(server):
    return run(server, "sudo -n apt-get update && sudo -n apt-get upgrade -y", timeout=1800)
