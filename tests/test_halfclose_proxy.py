"""Test stream relay close semantics using ephemeral loopback sockets."""
import asyncio
import gc
import time
from unittest.mock import patch
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"wan"))
from halfclose_proxy import relay, tracked_handler, wait_until_due

class HalfCloseTests(unittest.IsolatedAsyncioTestCase):
    async def test_concurrent_half_close_preserves_payload_and_reply(self):
        payload=bytes(range(256))*600
        answer=b"complete:"+payload[::-1]
        async def backend(r,w):
            try:
                got=await r.read()
                if got==payload:
                    w.write(answer)
                    await w.drain()
                w.write_eof()
            finally:
                w.close()
                await w.wait_closed()
        server=await asyncio.start_server(backend,"127.0.0.1",0)
        port=server.sockets[0].getsockname()[1]
        proxy=await asyncio.start_server(lambda r,w:relay(r,w,"127.0.0.1",port,.015,.015),"127.0.0.1",0)
        endpoint=proxy.sockets[0].getsockname()[1]
        async def client():
            r,w=await asyncio.open_connection("127.0.0.1",endpoint)
            try:
                w.write(payload)
                await w.drain()
                w.write_eof()
                self.assertEqual(await asyncio.wait_for(r.read(),5),answer)
            finally:
                w.close()
                await w.wait_closed()
        async with server,proxy:
            await asyncio.gather(*(client() for _ in range(8)))

    async def test_reverse_half_close_keeps_upload_open(self):
        seen=asyncio.get_running_loop().create_future()
        async def backend(r,w):
            try:
                w.write(b"server EOF")
                await w.drain()
                w.write_eof()
                seen.set_result(await r.read())
            finally:
                w.close()
                await w.wait_closed()
        server=await asyncio.start_server(backend,"127.0.0.1",0)
        port=server.sockets[0].getsockname()[1]
        proxy=await asyncio.start_server(lambda r,w:relay(r,w,"127.0.0.1",port,.015,.015),"127.0.0.1",0)
        async with server,proxy:
            r,w=await asyncio.open_connection("127.0.0.1",proxy.sockets[0].getsockname()[1])
            try:
                self.assertEqual(await asyncio.wait_for(r.read(),5),b"server EOF")
                w.write(b"client still sends")
                await w.drain()
                w.write_eof()
                self.assertEqual(await asyncio.wait_for(seen,5),b"client still sends")
            finally:
                w.close()
                await w.wait_closed()


    async def test_idle_connection_survives_gc(self):
        active=set()
        async def backend(r,w):
            try:
                got=await r.read()
                w.write(got)
                await w.drain()
                w.write_eof()
            finally:
                w.close()
                await w.wait_closed()
        server=await asyncio.start_server(backend,"127.0.0.1",0)
        proxy=await asyncio.start_server(
            tracked_handler(active,"127.0.0.1",server.sockets[0].getsockname()[1],.015,.015),
            "127.0.0.1",0)
        async with server,proxy:
            r,w=await asyncio.open_connection("127.0.0.1",proxy.sockets[0].getsockname()[1])
            try:
                for _ in range(5):
                    gc.collect()
                    await asyncio.sleep(.03)
                self.assertEqual(len(active),1)
                w.write(b"after idle")
                await w.drain()
                w.write_eof()
                self.assertEqual(await asyncio.wait_for(r.read(),5),b"after idle")
            finally:
                w.close()
                await w.wait_closed()
            for _ in range(100):
                if not active:break
                await asyncio.sleep(.02)
            self.assertFalse(active)


    async def test_early_timer_wakeup_does_not_release_before_deadline(self):
        # Deliberately wake the first sleep immediately. Subsequent sleeps
        # use the real scheduler; the deadline must still be respected.
        actual_sleep=asyncio.sleep
        calls=[]
        async def early(seconds):
            calls.append(seconds)
            if len(calls)==1:
                await actual_sleep(0)
            else:
                await actual_sleep(seconds)
        due=time.perf_counter()+.030
        with patch("halfclose_proxy.asyncio.sleep",side_effect=early):
            await wait_until_due(due)
        self.assertGreaterEqual(time.perf_counter(),due)
        self.assertGreaterEqual(len(calls),2)

if __name__=="__main__":unittest.main()
