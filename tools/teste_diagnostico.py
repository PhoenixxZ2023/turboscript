"""Testes de leitura, navegação e exportação do painel."""
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import diagnostico as d
from gerar_teste import gerar
from menu import VALUES, ROOT


class Diagnostico(unittest.TestCase):
    def test_memoria(self):
        dados = 'MemTotal: 2048 kB\nMemFree: 512 kB\nMemAvailable: 1024 kB\nCached: 64 kB\n'
        self.assertEqual(d.memoria(dados)['mem_used_percent'], '50%')
        with self.assertRaises(ValueError):
            d.memoria(dados.replace('1024', '4096'))

    def test_sessoes(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            for n, (uid, tipo, estado) in enumerate([(1010,'sshd','active'), (1010,'sshd','online'),
                                                   (1011,'sshd','closing'), (1012,'login','active')]):
                (pasta / str(n)).write_text(f'UID={uid}\nSERVICE={tipo}\nSTATE={estado}\n')
            self.assertEqual(d.sessoes(pasta), 'LOGIND • USUÁRIOS 1 • SESSÕES SSH 2')
            self.assertIn('INDISPONÍVEL', d.sessoes(pasta / 'ausente'))

    def test_catalogo(self):
        self.assertEqual(len(d.catalogo(d.MANIFESTO)), 32)
        with self.assertRaises(ValueError):
            d.catalogo(d.MANIFESTO + b'x')

    def test_tela(self):
        t = d.painel(VALUES, False)
        self.assertEqual(re.findall(r'\[(\d+)\]',t), '1 2 3 4 6 7 8 9 10 0'.split())
        self.assertIn('GERIR USUÁRIOS', t)
        self.assertNotIn('HERRAMIENTAS', t)
        self.assertNotIn('\033', t)

    def test_portatil(self):
        with tempfile.TemporaryDirectory() as tmp:
            arquivo = Path(tmp) / 'teste.py'
            conteudo = gerar()
            self.assertEqual(conteudo, (ROOT / 'TurboScript-teste.py').read_text())
            self.assertNotRegex(conteudo, r'\b(subprocess|socket|urllib|eval|exec|os\.system|os\.popen)\b')
            arquivo.write_text(conteudo)
            r = subprocess.run([sys.executable,'-I','-B',str(arquivo)], cwd=tmp, env={'PATH':''},
                               input='01\n\n02\n\n3\n\n4\n\n6\n\n7\n\n8\n\n9\n\n10\n\n5\n\n00\n',
                               text=True, capture_output=True, check=True, timeout=15)
            self.assertEqual(r.stdout.count('ENTER PARA VOLTAR'), 10)
            for rotulo in ('DISCO /', 'DESINSTALAÇÃO DESATIVADA', 'INÍCIO AUTOMÁTICO INALTERADO',
                           'OPÇÃO INVÁLIDA', '32 ENTRADAS'):
                self.assertIn(rotulo, r.stdout)
            self.assertNotIn('{', r.stdout)
            self.assertEqual(list(Path(tmp).iterdir()), [arquivo])


if __name__ == '__main__':
    unittest.main()
