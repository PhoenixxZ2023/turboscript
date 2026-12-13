#!/bin/sh
# Apenas consulta a memória disponível. Não grava arquivos nem reinicia serviços.
LC_ALL=C /usr/bin/awk '
    /^MemAvailable:/ { printf "MEMÓRIA DISPONÍVEL • %.0f MiB\n", $2 / 1024; ok=1 }
    END { if (!ok) exit 1 }
' /proc/meminfo
