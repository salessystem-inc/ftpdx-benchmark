"""Ephemeral loopback-only FTP fixture; never use production data."""
import os
import sys
from pyftpdlib.authorizers import DummyAuthorizer
from pyftpdlib.handlers import FTPHandler
from pyftpdlib.servers import FTPServer

auth = DummyAuthorizer()
auth.add_user("bench", os.environ["BENCHMARK_PASSWORD"], sys.argv[1], perm="elradfmwMT")
FTPHandler.authorizer = auth
server = FTPServer(("127.0.0.1", int(sys.argv[2])), FTPHandler)
server.max_cons = 64
server.max_cons_per_ip = 32
server.serve_forever()
