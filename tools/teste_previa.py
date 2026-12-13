"""Verificações offline da prévia e das rotinas de diagnóstico."""
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from menu import ROOT, render


class TestePrevia(unittest.TestCase):
    def test_original(self):
        data = (ROOT / 'PandaScript/adm-lite/menu').read_bytes()
        texto = render(data)
        self.assertEqual(re.findall(r'\[(\d+)\]', texto), '1 2 3 4 6 7 8 9 10 0'.split())
        self.assertEqual(re.sub(r'\033\[[0-9;]*m', '', render(data, True)), texto)
        self.assertNotIn('$', texto)
        self.assertNotIn('\033', texto)
        with self.assertRaises(ValueError):
            render(data + b'\n')

    def test_memoria(self):
        pastas = ['PandaScript/Otros/ejecutar/free-ram.sh', 'PandaScript/Otros/free-men.sh',
                  'SCRIPTS/tumbs.sh']
        with tempfile.TemporaryDirectory() as tmp:
            for nome in pastas:
                arq = ROOT / nome
                self.assertNotRegex(arq.read_text(), r'(/tmp|/var/log|killall|swapoff|systemctl|sysctl)')
                saida = subprocess.check_output(['/bin/sh', str(arq)], cwd=tmp, env={'PATH': ''},
                                                text=True, timeout=3)
                self.assertRegex(saida, r'^MEMÓRIA DISPONÍVEL • \d+ MiB\n$')
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_instaladores(self):
        for nome in ('PandaScript/setup', 'PandaScript/install', 'PandaScript/install2',
                     'SCRIPTS/setup.sh', 'SCRIPTS/updateadm'):
            path = ROOT / nome
            self.assertNotRegex(path.read_text(), r'curl|wget|sudo|/etc/|/bin/[^b]|\$\(')
            proc = subprocess.run(['/bin/bash', str(path)], env={'PATH': ''}, capture_output=True,
                                  timeout=3)
            self.assertEqual(proc.returncode, 1)
            self.assertIn(b'SUSPENSAS', proc.stderr)


if __name__ == '__main__':
    unittest.main()
