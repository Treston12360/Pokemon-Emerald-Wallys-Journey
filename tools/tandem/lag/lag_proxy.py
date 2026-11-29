#!/usr/bin/env python3
"""Test aid (Project Tandem, 2026-11-28): a TCP relay that holds every byte for DELAY ms each way - an internet
connection's delay on one machine (the real server showed ~40 ms there and back). Order is kept.
Usage: lag_proxy.py LISTEN_PORT TARGET_HOST:TARGET_PORT DELAY_MS"""
import asyncio, sys, time

LISTEN, TARGET, DELAY = int(sys.argv[1]), sys.argv[2], float(sys.argv[3]) / 1000.0
THOST, TPORT = TARGET.split(':')[0], int(TARGET.split(':')[1])

async def pipe(reader, writer):
    q = asyncio.Queue()
    async def feed():
        while True:
            data = await reader.read(65536)
            await q.put((time.monotonic() + DELAY, data))
            if not data:
                return
    async def drain():
        while True:
            due, data = await q.get()
            wait = due - time.monotonic()
            if wait > 0:
                await asyncio.sleep(wait)
            if not data:
                writer.close()
                return
            writer.write(data)
            await writer.drain()
    await asyncio.gather(feed(), drain(), return_exceptions=True)

async def handle(cr, cw):
    try:
        sr, sw = await asyncio.open_connection(THOST, TPORT)
    except OSError:
        cw.close()
        return
    await asyncio.gather(pipe(cr, sw), pipe(sr, cw), return_exceptions=True)

async def main():
    srv = await asyncio.start_server(handle, '127.0.0.1', LISTEN)
    async with srv:
        await srv.serve_forever()

asyncio.run(main())
