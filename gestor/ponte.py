#!/usr/bin/python3 -IB
"""Ponte TCP local com um único destino configurado pelo administrador."""
import asyncio
import sys

LOCAL = '127.0.0.1'


async def copiar(origem, destino):
    while True:
        parte = await asyncio.wait_for(origem.read(65536), 600)
        if not parte:
            if destino.can_write_eof():
                destino.write_eof()
            return
        destino.write(parte)
        await asyncio.wait_for(destino.drain(), 30)


async def atender(leitor, cliente, porta):
    servidor = None
    tarefas = []
    try:
        resposta, servidor = await asyncio.wait_for(asyncio.open_connection(LOCAL, porta), 5)
        tarefas = [asyncio.create_task(copiar(leitor, servidor)),
                   asyncio.create_task(copiar(resposta, cliente))]
        await asyncio.gather(*tarefas)
    except (OSError, asyncio.TimeoutError):
        pass
    finally:
        for tarefa in tarefas:
            tarefa.cancel()
        await asyncio.gather(*tarefas, return_exceptions=True)
        cliente.close()
        if servidor:
            servidor.close()


async def iniciar(origem, destino):
    servidor = await asyncio.start_server(lambda r,w: atender(r,w,destino), LOCAL, origem)
    async with servidor:
        await servidor.serve_forever()


if __name__ == '__main__':
    origem, destino = (int(arg.removeprefix(LOCAL+':')) for arg in sys.argv[1:])
    if not 1024 <= origem <= 65535 or not 1 <= destino <= 65535 or origem == destino:
        sys.exit('PORTAS INVÁLIDAS')
    asyncio.run(iniciar(origem, destino))
