"""Optional Linux CLI launcher: resource caps, not a security sandbox."""
#!/usr/bin/env python3
import json, os, signal, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent
MIB = 1024 * 1024

def run_limited(command, cwd, wall=90, cpu=60):
    import resource

    def limits():
        for kind, value in ((resource.RLIMIT_AS, 1536 * MIB), (resource.RLIMIT_CPU, cpu), (resource.RLIMIT_NOFILE, 64), (resource.RLIMIT_FSIZE, 8 * MIB), (resource.RLIMIT_CORE, 0)):
            resource.setrlimit(kind, (value, value))
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        p = subprocess.Popen(command, cwd=cwd, stdin=subprocess.DEVNULL, stdout=out, stderr=err, start_new_session=True, preexec_fn=limits)
        try:
            code = p.wait(timeout=wall)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            p.wait()
            return (2, b'{"status":"RESOURCE_LIMIT","reason":"Wall time exceeded"}\n', b'')
        if code < 0:
            return (2, (json.dumps({'status': 'EXECUTION_ABORTED', 'signal': -code}) + '\n').encode(), b'')
        out.seek(0)
        err.seek(0)
        return (code, out.read(), err.read())

def main(args):
    if sys.platform != 'linux':
        print('Linux required for this optional resource launcher', file=sys.stderr)
        return 2
    if not args or args[0] not in ('python', 'python-trust', 'node', 'node-trust'):
        print('Usage: python verify-limited.py {python|python-trust|node|node-trust} CLI_ARGS...', file=sys.stderr)
        return 2
    # Keep the caller's relative input paths; import only the packaged verifier.
    mode, *argv = args
    if mode.startswith('python'):
        module = 'povp.trust_cli' if mode.endswith('trust') else 'povp.verify_cli'
        bootstrap = f"""import sys,runpy;sys.path.insert(0,{str(ROOT / 'python')!r});runpy.run_module({module!r},run_name="__main__")"""
        command = [sys.executable, '-I', '-c', bootstrap, *argv]
    else:
        entry = 'trust-cli.mjs' if mode.endswith('trust') else 'cli.mjs'
        command = ['node', '--max-old-space-size=384', str(ROOT / 'typescript' / entry), *argv]
    try:
        code, out, err = run_limited(command, Path.cwd())
    except (OSError, subprocess.SubprocessError) as e:
        print(json.dumps({'status': 'EXECUTION_ABORTED', 'reason': str(e)}))
        return 2
    sys.stdout.buffer.write(out)
    sys.stderr.buffer.write(err)
    return code
if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
