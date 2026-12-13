"""Gera uma cópia independente do diagnóstico contendo somente texto de apresentação."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from menu import ROOT, VALUES, render


def gerar():
    fonte = (ROOT / 'tools/diagnostico.py').read_text()
    original = (ROOT / 'PandaScript/adm-lite/menu').read_bytes()
    modelo = render(original, True, {k: '{'+k+'}' for k in VALUES})
    dados = (ROOT / 'SHA256SUMS').read_bytes()
    trecho = (f'MANIFESTO = {dados!r}\nMODELO = {modelo!r}\n\n\n'
              'def tela(values):\n'
              '    texto = MODELO\n'
              '    for chave, valor in values.items():\n'
              '        texto = texto.replace("{" + chave + "}", valor)\n'
              '    return texto\n\n\n')
    return fonte[:fonte.index('# Dados da revisão')] + trecho + fonte[fonte.index('HASH ='):]


if __name__ == '__main__':
    sys.stdout.buffer.write(gerar().encode())
