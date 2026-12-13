"""Validação local em um contêiner descartável, sem acesso à rede."""
import hashlib
from pathlib import Path
import pwd
import subprocess
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import turboscript as t


class Gestor(unittest.TestCase):
    def test_entrada(self):
        for n in ['root', 'ts_', '-admin', 'ts_../fora', 'ts_joao:0', 'ts_m\n', 'ts_'+'a'*30]:
            self.assertRaises(t.Falha, t.nome_valido, n)
        for dias in (0, -1, 9999):
            self.assertRaises(t.Falha,t.validade,dias)
        self.assertEqual(len(t.catalogo(t.MANIFESTO)),32)
        self.assertRaises(ValueError, t.catalogo, t.MANIFESTO+b'!')

    def test_diagnostico(self):
        tela = t.painel(t.valores(), False)
        self.assertIn('GERIR USUÁRIOS',tela)
        self.assertNotIn('SIMULAÇÃO',tela)
        self.assertNotIn('VMESS',tela)
        self.assertIn('DISCO',t.diagnostico('1'))
        self.assertIn('SWAP',t.diagnostico('2'))

    def test_arquivos(self):
        self.assertEqual(t.verificar(Path('/nao-existe'))[:5], 'PASTA')
        self.assertRaises(t.Falha, t.localizar,'root')


@unittest.skipUnless(Path('/.dockerenv').exists() and Path('/work/ambiente-descartavel').exists(),
                     'Exige o contêiner descartável de CI')
class Integracao(unittest.TestCase):
    def test_instalar(self):
        self.assertFalse(t.existe(t.ALVO))
        self.assertFalse(t.existe(t.ATALHO))
        t.ATALHO.write_text('menu preexistente')
        t.instalar('instalar')
        self.assertEqual(t.ATALHO.read_text(),'menu preexistente')
        t.instalar('remover')
        self.assertEqual(t.ATALHO.read_text(),'menu preexistente')
        t.ATALHO.unlink()
        t.instalar('instalar')
        self.assertTrue(t.atalho_nosso())
        self.assertEqual(subprocess.check_output([str(t.ATALHO),'--versao'],text=True).strip(),t.VERSAO)
        anterior = t.ALVO.read_bytes()+b'\n# versao anterior\n'
        t.ALVO.write_bytes(anterior)
        t.instalar('instalar')
        self.assertEqual(t.ANTERIOR.read_bytes(), anterior)
        t.instalar('restaurar')
        self.assertEqual(t.ALVO.read_bytes(),anterior)
        t.instalar('remover')
        self.assertFalse(t.existe(t.ATALHO))
        self.assertFalse(t.existe(t.ALVO))

    def test_conta(self):
        nome = 'ts_validacao'
        pam = Path('/etc/pam.d/common-password')
        antes = hashlib.sha256(pam.read_bytes()).digest()
        t.criar(nome, 30)
        self.assertIn('BLOQUEADA',t.estado(nome))
        self.assertRaises(t.Falha,t.criar,nome,1)
        self.assertRaises(t.Falha,t.alterar,nome,'liberar')
        t.alterar(nome,'renovar',15)
        t.alterar(nome,'somar',5)
        self.assertEqual(t.localizar(nome),(t.validade(20),'bloqueada'))
        self.assertRaises(t.Falha,t.alterar,'root','bloquear')
        t.alterar(nome,'remover')
        self.assertRaises(KeyError,pwd.getpwnam,nome)
        self.assertEqual(antes,hashlib.sha256(pam.read_bytes()).digest())


if __name__ == '__main__':
    unittest.main(verbosity=2)
