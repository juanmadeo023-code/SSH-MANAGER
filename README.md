# VPS Manager Pro 3.0

Administrador CLI para gestionar varios VPS Ubuntu/Debian por SSH desde Linux, Termux o una sesión SSH (por ejemplo JuiceSSH). Interfaz ordenada con colores verde y amarillo.

## Funciones
- Registro de múltiples VPS (alias, host, usuario, puerto SSH y clave privada opcional).
- Estado: hostname, uptime, RAM y uso de disco.
- Puertos en escucha y consulta de firewall.
- Abrir/bloquear puertos con UFW o iptables.
- Gestión de servicios systemd: status/start/stop/restart.
- Actualización de paquetes APT con confirmación explícita.
- Configuración local protegida con permisos `0600`; no almacena contraseñas.
- Menú numérico compatible con terminal móvil; colores desactivables con `NO_COLOR=1`.

## Requisitos
- Python 3.10 o superior en el equipo desde el que administras.
- Cliente OpenSSH (`ssh`).
- En los VPS: Ubuntu o Debian, SSH habilitado y permisos `sudo` para las operaciones elegidas.
- Recomendado: autenticación SSH por clave. Verifica las huellas de host por un canal confiable antes de operar.

## Instalación
```bash
unzip vps-manager-pro-3.0.zip
cd vps-manager-pro
python3 -m venv .venv
. .venv/bin/activate
pip install -e .
vps-manager
```

En Android puedes ejecutar en Termux instalando Python y OpenSSH. Con JuiceSSH, conéctate al servidor de administración y ejecuta allí `vps-manager`.

## Seguridad importante
- No pegues ni guardes contraseñas en el archivo de configuración.
- Usa claves SSH protegidas y restringe quién puede acceder al equipo de administración.
- Las acciones de firewall, detención/reinicio de servicios y actualizaciones requieren escribir `CONFIRM`.
- El backend iptables de esta versión gestiona reglas IPv4; para persistencia tras reinicio configura `iptables-persistent` en cada VPS.
- El modo UFW requiere que UFW esté instalado y habilitado. `sudo -n` para consultas exige sudo no interactivo configurado; si no, verás el error de permisos.
- No se ejecutan comandos shell arbitrarios recibidos desde el usuario.

## Configuración
Los servidores se guardan en `~/.config/vps-manager/servers.json` (o en `$VPS_MANAGER_HOME`). Mantén ese archivo privado.

## Desarrollo
```bash
pip install -e ".[dev]"
pytest
```

MIT License.


## Bot de Telegram (opcional)
El bot corre en el equipo de administración y usa SSH para conectarse a los VPS. No expone un shell remoto.

```bash
export VPS_MANAGER_TELEGRAM_TOKEN="TOKEN_DEL_BOT"
export VPS_MANAGER_TELEGRAM_ADMINS="123456789,987654321"
vps-manager-telegram
```

Comandos privados:
- `/servers`
- `/status ALIAS`
- `/ports ALIAS`
- `/openport ALIAS PUERTO tcp CONFIRM`
- `/closeport ALIAS PUERTO tcp CONFIRM`
- `/help`

Solo acepta mensajes privados de los IDs configurados. Los cambios de firewall requieren la palabra `CONFIRM`. Esta versión del bot usa UFW para cambios de puertos. Protege el token como una contraseña y no lo publiques en GitHub.
