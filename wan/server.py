"""Private benchmark fixture. All client-facing ports are proxied."""
import os
import sys
from pyftpdlib.authorizers import DummyAuthorizer
from pyftpdlib.handlers import FTPHandler
from pyftpdlib.servers import FTPServer

if os.environ.get("GITHUB_ACTIONS") != "true" or os.environ.get("BENCHMARK_WAN") != "1":
    raise SystemExit("Isolated Actions fixture only")
if int(sys.argv[2]) != 40121:
    raise SystemExit("Unexpected fixture port")
auth = DummyAuthorizer()
auth.add_user("bench", os.environ["BENCHMARK_PASSWORD"], sys.argv[1], perm="elradfmwMT")
class Handler(FTPHandler):
    authorizer = auth
    passive_ports = range(41000, 41064)
    masquerade_address = "127.0.0.1"
    permit_foreign_addresses = False
    def ftp_PORT(self, line):
        self.respond("502 Active mode disabled for this passive-only test fixture.")
    def ftp_EPRT(self, line):
        self.respond("502 Active mode disabled for this passive-only test fixture.")
server=FTPServer(("127.0.0.2",40121),Handler)
server.max_cons=64
server.max_cons_per_ip=32
server.serve_forever()
