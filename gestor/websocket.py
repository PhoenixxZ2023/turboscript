#!/usr/bin/python3 -IB
"""Inicia o Websockify da distribuição somente com os dois endereços locais."""
import os
import re
import sys

enderecos = sys.argv[1:]
if len(enderecos) != 2 or not all(re.fullmatch(r'127\.0\.0\.1:[1-9][0-9]{0,4}', x) for x in enderecos):
    sys.exit('ENDEREÇO INVÁLIDO')
origem, destino = (int(x.split(':')[1]) for x in enderecos)
if not 1024 <= origem <= 65535 or destino > 65535 or origem == destino:
    sys.exit('PORTAS INVÁLIDAS')
os.execv('/usr/bin/python3', ['python3','-IB','/usr/bin/websockify',*enderecos])
