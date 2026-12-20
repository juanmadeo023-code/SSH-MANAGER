import shlex
import subprocess

def ssh_base(server):
    args = ["ssh", "-p", str(server.get("port", 22)),
            "-o", "BatchMode=yes", "-o", "ConnectTimeout=8",
            "-o", "StrictHostKeyChecking=accept-new"]
    key = server.get("identity_file", "")
    if key:
        args += ["-i", key]
    args.append(f"{server['user']}@{server['host']}")
    return args

def run(server, command, timeout=30):
    # El comando es una operación interna construida por el programa, no entrada shell libre.
    return subprocess.run(ssh_base(server) + [command], text=True,
                          capture_output=True, timeout=timeout, check=False)

def shell_quote(value):
    return shlex.quote(str(value))
