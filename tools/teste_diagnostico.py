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

    def test_simulacao(self):
        from unittest.mock import patch
        t = d.Ensaio()
        with patch.object(d, 'ler', side_effect=['Visitante', '30', 'Visitante', '3', '31',
                                               'Visitante', 'Visitante', '1', '30', 'Visitante',
                                               'Visitante', '', 'Visitante', 's']):
            self.assertIn('CRIADA', t.usuario(1))
            self.assertIn('VENCIDA', t.usuario(3))
            self.assertIn('BLOQUEADA', t.usuario(8))
            self.assertIn('BLOQUEADA', t.usuario(3))
            self.assertIn('ATIVA', t.usuario(8))
            self.assertIn('CANCELADO', t.usuario(2))
            self.assertIn('REMOVIDA', t.usuario(2))
        self.assertEqual(t.contas, {})
        self.assertIn('ATIVADO NA SIMULAÇÃO', t.acao('9', 13))
        self.assertIn('DESATIVADO NA SIMULAÇÃO', t.acao('9', 13))
        self.assertEqual(d.Ensaio().ativos, set())

    def test_rotulos(self):
        self.assertEqual(len(d.GRUPOS['9'][1]), 30)
        for titulo, itens in d.GRUPOS.values():
            for texto in (titulo, *itens.values()):
                self.assertEqual(texto, texto.upper())
                self.assertNotRegex(texto, r'CONTRASEÑA|USUARIO|HERRAMIENTA|VOLVER|REGRESAR|ACTUALIZAR')
        self.assertIn('\033[1;', d.painel(VALUES, True))
        self.assertNotIn('Bad/VPN', d.painel(VALUES, False))

    def test_verificacao_local(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / 'udp-amd64').write_bytes(b'invalido')
            (p / 'vpn-amd64').symlink_to('udp-amd64')
            r = d.verificar(p)
            self.assertIn('0/32', r)
            self.assertIn('DIVERGENTE • udp-amd64', r)
            self.assertIn('NÃO VERIFICADO • vpn-amd64', r)

    def test_portatil(self):
        with tempfile.TemporaryDirectory() as tmp:
            arquivo = Path(tmp) / 'teste.py'
            conteudo = gerar()
            self.assertEqual(conteudo, (ROOT / 'TurboScript-teste.py').read_text())
            self.assertNotRegex(conteudo, r'\b(subprocess|socket|urllib|eval|exec|os\.system|os\.popen)\b')
            arquivo.write_text(conteudo)
            r = subprocess.run([sys.executable,'-I','-B',str(arquivo)], cwd=tmp, env={'PATH':''},
                               input=('01\n01\nVisitante\n30\n\n04\n\n00\n02\n06\n\n00\n'
                                      '3\n\n4\n\n6\n\n7\n05\n\n00\n8\n\n9\n13\n\n00\n'
                                      '10\n1\n\n0\n5\n\n00\n'),
                               text=True, capture_output=True, check=True, timeout=15)
            self.assertEqual(r.stdout.count('ENTER PARA VOLTAR'), 11)
            for rotulo in ('Visitante • SSH', 'ATIVADO NA SIMULAÇÃO', 'DISCO /', 'DESINSTALAÇÃO DESATIVADA', 'INÍCIO AUTOMÁTICO INALTERADO',
                           'OPÇÃO INVÁLIDA', '32 ENTRADAS'):
                self.assertIn(rotulo, r.stdout)
            self.assertNotIn('{', r.stdout)
            self.assertEqual(list(Path(tmp).iterdir()), [arquivo])


if __name__ == '__main__':
    unittest.main()
