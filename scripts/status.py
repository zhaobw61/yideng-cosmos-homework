#!/usr/bin/env python3
"""读取真实 RPC，比较两次区块高度。"""
import json
import time
import urllib.request

def status():
    with urllib.request.urlopen('http://127.0.0.1:28657/status', timeout=5) as response:
        payload = json.load(response)
    if 'error' in payload:
        raise RuntimeError(payload['error'])
    return payload['result']

first = status()
print('Chain ID:', first['node_info']['network'])
print('节点名称:', first['node_info']['moniker'])
a = int(first['sync_info']['latest_block_height'])
time.sleep(8)
second = status()
b = int(second['sync_info']['latest_block_height'])
print('区块高度:', a, '->', b)
assert first['node_info']['network'] == 'yideng-token-1', '链 ID 不匹配'
assert b > a, '高度未增长，请检查节点日志'
print('验收通过：自己的链正在出块。')
