"""为练习页面提供 HTTP 服务，并转发固定的只读 RPC 请求。"""
import json
import re
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.error import HTTPError
from urllib.request import ProxyHandler, build_opener

ROOT = Path(__file__).resolve().parent
RPC_BASE = 'http://127.0.0.1:28657'
opener = build_opener(ProxyHandler({}))


class Handler(BaseHTTPRequestHandler):
    def respond(self, status, content, content_type):
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(content)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        url = urlsplit(self.path)
        if self.path in ('/', '/index.html'):
            self.respond(200, (ROOT / 'index.html').read_bytes(),
                         'text/html; charset=utf-8')
        elif self.path == '/api/validators':
            try:
                completed = subprocess.run([
                    str(ROOT.parent / 'bin/yidengd'), 'query', 'staking', 'validators',
                    '--node', 'tcp://127.0.0.1:28657',
                    '--home', str(ROOT.parent / 'data/token-node'), '--output', 'json'
                ], capture_output=True, text=True, timeout=7)
                if completed.returncode:
                    data = {'error': {'message': '验证者查询失败：' + completed.stderr.strip()[-1200:]}}
                    code = 502
                else:
                    data = json.loads(completed.stdout)
                    code = 200
                self.respond(code, json.dumps(data, ensure_ascii=False).encode(),
                             'application/json; charset=utf-8')
            except (OSError, ValueError, subprocess.TimeoutExpired):
                self.respond(502, json.dumps({'error': {
                    'message': '验证者查询未完成，请检查节点和 bin/yidengd。'
                }}, ensure_ascii=False).encode(), 'application/json; charset=utf-8')
        elif url.path == '/api/balances':
            params = parse_qs(url.query, keep_blank_values=True)
            addresses = params.get('address', [])
            if (set(params) != {'address'} or len(addresses) != 1
                    or not re.fullmatch(r'cosmos1[023456789acdefghjklmnpqrstuvwxyz]{38}', addresses[0])):
                self.respond(400, json.dumps({'error': {'message': '请输入有效的 cosmos 账户地址。'}},
                             ensure_ascii=False).encode(), 'application/json; charset=utf-8')
                return
            try:
                # 参数列表直接传给程序，不经过 shell；查询不需要钱包私钥。
                completed = subprocess.run([
                    str(ROOT.parent / 'bin/yidengd'), 'query', 'bank', 'balances', addresses[0],
                    '--node', 'tcp://127.0.0.1:28657',
                    '--home', str(ROOT.parent / 'data/token-node'), '--output', 'json'
                ], capture_output=True, text=True, timeout=7)
                if completed.returncode:
                    data = {'error': {'message': '节点余额查询失败：' + completed.stderr.strip()[-1200:]}}
                    code = 502
                else:
                    data = json.loads(completed.stdout)
                    code = 200
                self.respond(code, json.dumps(data, ensure_ascii=False).encode(),
                             'application/json; charset=utf-8')
            except (OSError, ValueError, subprocess.TimeoutExpired):
                self.respond(502, json.dumps({'error': {
                    'message': '余额查询未完成，请检查节点是否运行及 bin/yidengd 是否存在。'
                }}, ensure_ascii=False).encode(), 'application/json; charset=utf-8')
        elif self.path == '/rpc/status' or url.path in ('/rpc/block', '/rpc/tx'):
            target = RPC_BASE + '/status'
            if url.path == '/rpc/tx':
                params = parse_qs(url.query, keep_blank_values=True)
                hashes = params.get('hash', [])
                if (set(params) != {'hash'} or len(hashes) != 1
                        or not re.fullmatch(r'[0-9a-fA-F]{64}', hashes[0])):
                    self.respond(400, json.dumps({'error': {
                        'message': '交易哈希必须是 64 位十六进制字符。'
                    }}, ensure_ascii=False).encode(), 'application/json; charset=utf-8')
                    return
                target = RPC_BASE + '/tx?' + urlencode({'hash': '0x' + hashes[0]})
            if url.path == '/rpc/block':
                params = parse_qs(url.query, keep_blank_values=True)
                heights = params.get('height', [])
                if (set(params) != {'height'} or len(heights) != 1
                        or not heights[0].isascii() or not heights[0].isdigit()
                        or len(heights[0]) > 19 or int(heights[0]) < 1
                        or int(heights[0]) > 9223372036854775807):
                    self.respond(400, json.dumps({'error': {
                        'message': '区块高度必须是有效的正整数。'
                    }}, ensure_ascii=False).encode(), 'application/json; charset=utf-8')
                    return
                target = RPC_BASE + '/block?' + urlencode({'height': heights[0]})
            try:
                with opener.open(target, timeout=5) as response:
                    data = json.load(response)
                self.respond(200, json.dumps(data).encode(), 'application/json')
            except HTTPError as error:
                try:
                    data = json.loads(error.read())
                except ValueError:
                    data = {'error': {'message': f'节点返回 HTTP {error.code}'}}
                self.respond(502, json.dumps(data).encode(), 'application/json')
            except (OSError, ValueError):
                body = json.dumps({'error': {
                    'message': '无法连接练习节点，请确认节点正在监听 127.0.0.1:28657。'
                }}, ensure_ascii=False).encode()
                self.respond(502, body, 'application/json; charset=utf-8')
        else:
            self.respond(404, b'Not found', 'text/plain')


if __name__ == '__main__':
    server = ThreadingHTTPServer(('127.0.0.1', 8080), Handler)
    print('浏览器打开：http://127.0.0.1:8080；按 Ctrl+C 停止。', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
