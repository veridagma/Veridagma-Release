"""Exercise the actual Linux resource limits in child processes, not mocks."""
import importlib.util, sys, signal
from pathlib import Path
root = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('limited', root / 'verify-limited.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def run(code, **kw):
    return m.run_limited([sys.executable, '-I', '-c', code], root, **kw)
assert run('print("ok")')[1] == b'ok\n'
code, out, err = run('import time;time.sleep(10)', wall=0.2)
assert code == 2 and b'Wall time exceeded' in out
code, out, err = run('while True: pass', wall=5, cpu=1)
assert code == 2 and b'EXECUTION_ABORTED' in out
code, out, err = run('import resource;assert resource.getrlimit(resource.RLIMIT_AS)==(1536*1024**2,)*2;assert resource.getrlimit(resource.RLIMIT_NOFILE)==(64,64);assert resource.getrlimit(resource.RLIMIT_FSIZE)==(8*1024**2,)*2;\ntry: bytearray(2*1024**3)\nexcept MemoryError: print("memory capped")')
assert code == 0 and b'memory capped' in out
print('PASS 4 Linux launcher checks (normal, wall, CPU, memory/file/descriptor limits)')
