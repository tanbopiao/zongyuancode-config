#!/usr/bin/env python3
"""ZongyuanCode ZR MCP server 端到端测试（权威版，已验证通过）"""
import json
import select
import subprocess
import sys
import time

p = subprocess.Popen(['python3', 'server.py'],
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                     stderr=subprocess.PIPE, cwd=sys.path[0])


def send(m):
    b = json.dumps(m, ensure_ascii=False).encode('utf-8')
    p.stdin.write(f'Content-Length: {len(b)}\r\n\r\n'.encode() + b)
    p.stdin.flush()


def read1_t(t):
    r, _, _ = select.select([p.stdout], [], [], t)
    return p.stdout.read1(1) if r else b''


def wait_frame(t=30):
    hdr = b''
    dl = time.time() + t
    while b'\r\n\r\n' not in hdr:
        if time.time() > dl:
            return {'error': 'hdr-timeout', 'have': len(hdr)}
        c = read1_t(0.5)
        if c:
            hdr += c
    head, _, _ = hdr.partition(b'\r\n\r\n')
    n = 0
    for line in head.split(b'\r\n'):
        if line.lower().startswith(b'content-length:'):
            n = int(line.split(b':')[1].strip())
    body = b''
    while len(body) < n:
        if time.time() > dl:
            return {'error': 'body-timeout', 'have': len(body), 'need': n}
        c = read1_t(0.5)
        if c:
            body += c
    return json.loads(body.decode('utf-8'))


def call(name, args, ft=45):
    send({'jsonrpc': '2.0', 'id': int(time.time() * 1000) % 100000,
          'method': 'tools/call', 'params': {'name': name, 'arguments': args}})
    return wait_frame(ft)


results = []

# 1. initialize
send({'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {}})
r = wait_frame(10)
ok = r.get('result', {}).get('serverInfo', {}).get('name') == 'zongyuan-mcp-server'
results.append(('initialize', 'PASS' if ok else f'FAIL {str(r)[:150]}'))
send({'jsonrpc': '2.0', 'method': 'notifications/initialized', 'params': {}})

# 2. tools/list
send({'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list', 'params': {}})
r = wait_frame(10)
names = [t['name'] for t in r.get('result', {}).get('tools', [])]
results.append(('tools/list', f"PASS {names}" if names == ['zr_ping', 'zr_truth_report', 'zr_truth_query', 'zr_memory_get'] else f'FAIL {names}'))

# 3. zr_ping
r = call('zr_ping', {})
text = r.get('result', {}).get('content', [{}])[0].get('text', '')
results.append(('zr_ping', f"PASS {text[:120]}" if '"ok": true' in text else f'FAIL {text}'))

# 4. zr_truth_report 真实上报
r = call('zr_truth_report', {
    'key': 'LOCK.ZONGYUANCODE-M1.MCP-AUTH.20261026',
    'value': {'event': 'ZongyuanCode MCP server 权威端到端验证', 'module': 'zongyuan-mcp-server', 'tools': 4,
              'did': 'DID-BR-000002', 'anchor': 'Ω₀⊂⊙∞⊂Ω'},
    'truth_type': 'meta_law'}, 45)
text = r.get('result', {}).get('content', [{}])[0].get('text', '')
results.append(('zr_truth_report', f"PASS {text[:220]}" if '"ok": true' in text else f'FAIL {text[:300]}'))

p.kill()
print('\n'.join(f'[{tag}] {msg}' for tag, msg in results))
