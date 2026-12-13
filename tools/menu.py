"""Prévia do menu original sem executar Bash, comandos ou módulos da VPS."""
import hashlib
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = 'a5ebe445a70e631b1f03ba094c8498d21e4dd797d2df2504b3cc975ceef27feb'
VALUES = {
    'TOP': '‣', 'flech': '➮', 'mem_total': '2G', 'mem_free': '1G',
    'mem_used': '1G', 'mem_used_percent': '50%', 'cpu_used': '4%', 'mem_cache': '128M',
    '_opti': ' [OFF]', '_autorun': ' [OFF]', '_badvpn': ' [OFF]',
    '_tcpspeed': ' [OFF]', 'VERIFICAR_PID': ' [OFF]', 'cor[3]': '\033[1;37m'
}


def render(data, color=False, values=None):
    values = VALUES if values is None else values
    if hashlib.sha256(data).hexdigest() != ORIGINAL:
        raise ValueError('MENU DIFERENTE DO ORIGINAL. REVISE O ARQUIVO.')
    source = data.decode().split('start_menu () {', 1)[1].split('#chekKEY &>', 1)[0]
    rows = []
    for line in source.splitlines():
        if line.strip() in ('msg -bar', 'msg -bar1'):
            rows.append('\033[38;5;129m' + '━' * 55 + '\033[0m')
        elif line.startswith(('echo -e "', 'echo -ne "')):
            label = line.partition(' # ')[0].split('"', 1)[1].rsplit('"', 1)[0]
            label = label.replace('" && echo -e "', '').replace('$(msg -bra "', '').replace('")', '')
            label = re.sub(r'\$\{([^}]+)\}|\$(\w+)', lambda m: values[m[1] or m[2]], label)
            rows.append(label.replace(r'\033', '\033').replace(r'\e', '\033') + '\033[0m')
    screen = '\n'.join(rows)
    return screen if color else re.sub(r'\033\[[0-9;]*m', '', screen)


if __name__ == '__main__':
    try:
        display = render((ROOT / 'PandaScript/adm-lite/menu').read_bytes(), sys.stdout.isatty())
    except (OSError, ValueError) as error:
        raise SystemExit(str(error))
    print('TESTE VISUAL • DADOS SIMULADOS • AÇÕES DESATIVADAS')
    print(display)
