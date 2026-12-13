#!/bin/bash
printf '%s\n' 'INSTALAÇÃO E ATUALIZAÇÃO SUSPENSAS DURANTE A AUDITORIA.' >&2
printf '%s\n' 'PARA TESTAR O MENU, EXECUTE python3 -I tools/menu.py NA RAIZ DA CÓPIA REVISADA.' >&2
return 1 2>/dev/null || exit 1
