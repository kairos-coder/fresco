#!/usr/bin/env python3
"""Deterministic frame capture via raw CDP websocket (stdlib only).
Usage: capture.py <html_path> <out_mp4> <total_seconds>
Time map: piecewise linear episode-time -> scene-time.
"""
import socket, base64, os, json, struct, subprocess, sys, time, urllib.request

HTML = os.path.abspath(sys.argv[1]); OUT = sys.argv[2]
SEG = [(14.0, 0.0, 13.96)]
FPS = 24
TOTAL = sum(s[0] for s in SEG)
N = int(round(TOTAL * FPS))

def scene_t(et):
    acc = 0.0
    for dur, a, b in SEG:
        if et <= acc + dur:
            return a + (b - a) * ((et - acc) / dur)
        acc += dur
    return SEG[-1][2]

class WS:
    def __init__(self, url):
        # ws://127.0.0.1:PORT/path
        rest = url[5:]; hostport, path = rest.split('/', 1); path = '/' + path
        host, port = hostport.split(':')
        self.s = socket.create_connection((host, int(port)))
        key = base64.b64encode(os.urandom(16)).decode()
        req = (f"GET {path} HTTP/1.1\r\nHost: {hostport}\r\nUpgrade: websocket\r\n"
               f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n")
        self.s.sendall(req.encode())
        buf = b''
        while b'\r\n\r\n' not in buf:
            buf += self.s.recv(4096)
        assert b'101' in buf.split(b'\r\n')[0], buf[:200]
        self.buf = buf.split(b'\r\n\r\n', 1)[1]
        self.mid = 0
    def _read(self, n):
        while len(self.buf) < n:
            chunk = self.s.recv(1 << 20)
            if not chunk: raise ConnectionError('ws closed')
            self.buf += chunk
        out, self.buf = self.buf[:n], self.buf[n:]
        return out
    def send(self, obj):
        self.mid += 1; obj['id'] = self.mid
        data = json.dumps(obj).encode()
        mask = os.urandom(4)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
        ln = len(data)
        if ln < 126: hdr = bytes([0x81, 0x80 | ln])
        elif ln < 65536: hdr = bytes([0x81, 0x80 | 126]) + struct.pack('>H', ln)
        else: hdr = bytes([0x81, 0x80 | 127]) + struct.pack('>Q', ln)
        self.s.sendall(hdr + mask + masked)
        return self.mid
    def recv_msg(self):
        payload = b''
        while True:
            h = self._read(2); fin = h[0] & 0x80; op = h[0] & 0x0f; ln = h[1] & 0x7f
            if ln == 126: ln = struct.unpack('>H', self._read(2))[0]
            elif ln == 127: ln = struct.unpack('>Q', self._read(8))[0]
            data = self._read(ln) if ln else b''
            if op == 9:  # ping -> pong
                mask = os.urandom(4)
                masked = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
                self.s.sendall(bytes([0x8a, 0x80 | len(data)]) + mask + masked)
                continue
            payload += data
            if fin: return payload
    def call(self, method, params=None):
        mid = self.send({'method': method, 'params': params or {}})
        while True:
            m = json.loads(self.recv_msg())
            if m.get('id') == mid:
                if 'error' in m: raise RuntimeError(f"{method}: {m['error']}")
                return m.get('result', {})

def main():
    port = 9347
    prof = '/tmp/crow-kf-chrome-profile'
    chrome = subprocess.Popen(['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox',
        '--hide-scrollbars', f'--remote-debugging-port={port}', f'--user-data-dir={prof}',
        '--window-size=720,1280', '--force-device-scale-factor=1',
        'file://' + HTML + '?still=0'],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        ws_url = None
        for _ in range(100):
            try:
                tabs = json.load(urllib.request.urlopen(f'http://127.0.0.1:{port}/json', timeout=2))
                for t in tabs:
                    if t.get('type') == 'page' and 'webSocketDebuggerUrl' in t:
                        ws_url = t['webSocketDebuggerUrl']; break
                if ws_url: break
            except Exception: pass
            time.sleep(0.2)
        assert ws_url, 'no CDP page'
        ws = WS(ws_url)
        ws.call('Page.enable'); ws.call('Runtime.enable')
        ws.call('Emulation.setDeviceMetricsOverride',
                {'width': 720, 'height': 1280, 'deviceScaleFactor': 1, 'mobile': True})
        time.sleep(1.0)
        r = ws.call('Runtime.evaluate', {'expression':
            'JSON.stringify({dur:window.__scene.duration,beats:window.__scene.beats})',
            'returnByValue': True})
        print('scene:', r['result']['value'], flush=True)
        ff = subprocess.Popen(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
            '-f', 'image2pipe', '-framerate', str(FPS), '-i', '-',
            '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', str(FPS),
            '-vf', 'scale=720:1280', OUT], stdin=subprocess.PIPE)
        for i in range(N):
            et = i / FPS; st = scene_t(et)
            ws.call('Runtime.evaluate', {'expression': f'window.__scene.setBeat({st:.4f})'})
            shot = ws.call('Page.captureScreenshot', {'format': 'jpeg', 'quality': 90})
            data = base64.b64decode(shot['data'])
            ff.stdin.write(data)
            if i in (12,36,72,120,168,216,264,312):
                open(f'/tmp/crow-kf-still-{i//24}.jpg','wb').write(data)
            if i % 120 == 0: print(f'frame {i}/{N} ep={et:.1f} scene={st:.2f}', flush=True)
        ff.stdin.close(); ff.wait()
        print('done', N, 'frames', TOTAL, 's ->', OUT, flush=True)
    finally:
        chrome.terminate()

if __name__ == '__main__':
    main()
