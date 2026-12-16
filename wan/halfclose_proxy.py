"""Private TCP-stream delay fixture. Preserve ordering and TCP half-close.

No packet RTT, handshake, link rate, jitter or loss emulation claim.
Each received chunk is scheduled against its own arrival time.
"""
import asyncio
import os
import sys
import time
from pathlib import Path

PORTS=(40121,*range(41000,41064))
CHUNK=65536
QUEUE=64

async def wait_until_due(due):
    # Event loops may wake a timer early, particularly on Windows. Use the
    # high-resolution performance counter for actual release deadlines.
    while True:
        remaining=due-time.perf_counter()
        if remaining<=0:return
        await asyncio.sleep(remaining)

async def delayed_copy(reader,writer,delay):
    q=asyncio.Queue(maxsize=QUEUE)
    async def receive():
        while True:
            data=await reader.read(CHUNK)
            await q.put((time.perf_counter()+delay,data))
            if not data:return
    async def send():
        while True:
            due,data=await q.get()
            await wait_until_due(due)
            if not data:
                # Flush the scheduled payload before forwarding FIN. The reverse
                # direction remains alive until it independently receives EOF.
                await writer.drain()
                if not writer.can_write_eof():
                    raise RuntimeError("TCP transport cannot propagate half-close")
                writer.write_eof()
                return
            writer.write(data)
            await writer.drain()
    tasks=[asyncio.create_task(receive()),asyncio.create_task(send())]
    try:
        await asyncio.gather(*tasks)
    finally:
        for t in tasks:
            if not t.done():t.cancel()
        await asyncio.gather(*tasks,return_exceptions=True)

async def relay(reader,writer,host,port,up,down):
    other=None
    tasks=[]
    try:
        peer,other=await asyncio.open_connection(host,port)
        tasks=[asyncio.create_task(delayed_copy(reader,other,up)),
               asyncio.create_task(delayed_copy(peer,writer,down))]
        await asyncio.gather(*tasks)
    except (ConnectionError,OSError,RuntimeError) as exc:
        # Test endpoints only. No user payloads or credentials in relay logs.
        print(f"relay {port}: {type(exc).__name__}",flush=True)
    finally:
        for t in tasks:
            if not t.done():t.cancel()
        if tasks:await asyncio.gather(*tasks,return_exceptions=True)
        for w in (writer,other):
            if w is not None:
                w.close()
                try:await asyncio.wait_for(w.wait_closed(),3)
                except (OSError,asyncio.TimeoutError):pass

def tracked_handler(active,host,port,up,down):
    # asyncio's task registry uses weak references. Hold each connection task
    # until both directions finish, including when no socket data is in flight.
    def accepted(reader,writer):
        task=asyncio.create_task(relay(reader,writer,host,port,up,down))
        active.add(task)
        def completed(t):
            active.discard(t)
            if not t.cancelled():
                exc=t.exception()
                if exc is not None:
                    print(f"relay {port} task: {type(exc).__name__}",flush=True)
        task.add_done_callback(completed)
    return accepted

async def serve(target,ready):
    servers=[]
    active=set()
    up=target//2/1000
    down=(target-target//2)/1000
    try:
        for port in PORTS:
            server=await asyncio.start_server(
                tracked_handler(active,"127.0.0.2",port,up,down),
                "127.0.0.1",port)
            servers.append(server)
        ready.write_text("ready",encoding="utf-8")
        print(f"Listening on {len(servers)} loopback ports; target {target} ms",flush=True)
        await asyncio.gather(*(s.serve_forever() for s in servers))
    finally:
        for s in servers:s.close()
        await asyncio.gather(*(s.wait_closed() for s in servers))
        pending=list(active)
        for task in pending:task.cancel()
        if pending:await asyncio.gather(*pending,return_exceptions=True)

if __name__=="__main__":
    if os.name!="nt" or os.environ.get("GITHUB_ACTIONS")!="true":
        raise SystemExit("Isolated Windows Actions fixture only")
    target=int(sys.argv[1])
    if target not in (10,30,50,100,200):raise SystemExit("Invalid delay")
    # Windows 2022 / Python 3.12: the default monotonic clock can be much
    # coarser than perf_counter. Match the event-loop clock to our deadlines
    # and request 1 ms timer resolution for this relay process only.
    import ctypes
    class PrecisionLoop(asyncio.ProactorEventLoop):
        def __init__(self):
            super().__init__()
            self._clock_resolution=time.get_clock_info("perf_counter").resolution
        def time(self):
            return time.perf_counter()
    mm=ctypes.WinDLL("winmm")
    mm.timeBeginPeriod.argtypes=[ctypes.c_uint]
    mm.timeBeginPeriod.restype=ctypes.c_uint
    mm.timeEndPeriod.argtypes=[ctypes.c_uint]
    mm.timeEndPeriod.restype=ctypes.c_uint
    if mm.timeBeginPeriod(1)!=0:
        raise SystemExit("Cannot request 1 ms Windows timer resolution")
    try:
        print("Relay timing: perf_counter deadline, Proactor precision clock, 1 ms timer request",flush=True)
        with asyncio.Runner(loop_factory=PrecisionLoop) as runner:
            runner.run(serve(target,Path(sys.argv[2])))
    finally:
        mm.timeEndPeriod(1)
