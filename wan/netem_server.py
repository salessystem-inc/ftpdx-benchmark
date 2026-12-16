"""Private passive FTP fixture for disposable NetEm namespaces."""
import os
import sys
from pyftpdlib.authorizers import DummyAuthorizer
from pyftpdlib.handlers import FTPHandler
from pyftpdlib.servers import FTPServer
if os.getenv("GITHUB_ACTIONS")!="true" or os.getenv("BENCHMARK_NETEM")!="1" or int(sys.argv[2])!=40121:
    raise SystemExit("Isolated NetEm Actions fixture only")
auth=DummyAuthorizer()
auth.add_user("bench",os.environ["BENCHMARK_PASSWORD"],sys.argv[1],perm="elradfmwMT")
class Handler(FTPHandler):
    authorizer=auth
    passive_ports=range(41000,41064)
    permit_foreign_addresses=False
    def ftp_PORT(self,line):
        self.respond("502 Active mode disabled for this passive-only benchmark")
    def ftp_EPRT(self,line):
        self.respond("502 Active mode disabled for this passive-only benchmark")
server=FTPServer(("192.0.2.2",40121),Handler)
server.max_cons=64
server.max_cons_per_ip=32
server.serve_forever()
