"""Run with python -S and PYTHONPATH set to repo + cryptography install directory."""
import importlib.abc
import socket
import sys
import unittest
from pathlib import Path

class Block(importlib.abc.MetaPathFinder):

    def find_spec(self, fullname, path=None, target=None):
        if fullname.split('.')[0] in ('numpy', 'scipy', 'veridagma') or fullname.endswith('_solver') or fullname in ('povp.solver', 'povp.api'):
            raise ImportError('Blocked numerical/private module: ' + fullname)
        return None
sys.meta_path.insert(0, Block())

def deny(*a, **k):
    raise AssertionError('Network disabled for tests')
socket.socket = deny
socket.create_connection = deny
socket.getaddrinfo = deny
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
suite = unittest.defaultTestLoader.discover(str(Path(__file__).resolve().parent), pattern='test_*.py')
r = unittest.TextTestRunner(verbosity=2).run(suite)
assert 'numpy' not in sys.modules and 'scipy' not in sys.modules
raise SystemExit(0 if r.wasSuccessful() else 1)
