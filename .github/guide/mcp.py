"""Talks to an MCP server over stdio: initialize, list the tools, build one wall, save an IFC file."""
import json, subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

p = subprocess.Popen(sys.argv[1:], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding='utf-8')
n = 0

def call(method, params):
    global n
    n += 1
    p.stdin.write(json.dumps({'jsonrpc': '2.0', 'id': n, 'method': method, 'params': params}) + '\n'); p.stdin.flush()
    while True:
        line = p.stdout.readline()
        assert line, 'the server closed'
        m = json.loads(line)
        if m.get('id') == n:
            assert 'error' not in m, m
            return m['result']

print(call('initialize', {'protocolVersion': '2025-06-18', 'capabilities': {}, 'clientInfo': {'name': 'guide-check', 'version': '1'}})['serverInfo'])
p.stdin.write('{"jsonrpc":"2.0","method":"notifications/initialized"}\n'); p.stdin.flush()
tools = {t['name']: t for t in call('tools/list', {})['tools']}
print(sorted(tools))
print(json.dumps(tools['supercad_run'], ensure_ascii=False)[:900])
print(json.dumps(tools['supercad_export'], ensure_ascii=False)[:600])
r = call('tools/call', {'name': 'supercad_run', 'arguments': {'ops': [
    {'op': 'arch.level.create', 'name': '1F', 'z': 0.0},
    {'op': 'arch.wall.create', 'axis': [[0, 0], [5, 0]], 'level': '1F', 'height': 2.8, 'thickness': 0.2}]}})
print(json.dumps(r, ensure_ascii=False)[:900])
assert not r.get('isError'), r
p.stdin.close(); p.wait(20)
