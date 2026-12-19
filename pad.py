"""PedalPad. Local two-key controller for Windows."""
import ctypes as c
import ipaddress, os, secrets, socket, sys, threading, time, webbrowser
from pathlib import Path
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/'vendor'))
import qrcode
from websockets.sync.server import serve
from websockets.exceptions import ConnectionClosed

PORT = 8769
TOKEN = secrets.token_urlsafe(16)
PAGE = (ROOT/'phone.html').read_text(encoding='utf8')
TEST = '--test' in sys.argv
busy = threading.Lock()
lock = threading.Lock()
held = 0
stopping = False
keys = [(0x4b, True), (0x4d, True)] if '--ad' not in sys.argv else [(0x1e,False),(0x20,False)]

def input_layout(ptr):
    class Keyboard(c.Structure):
        _fields_ = [('vk', c.c_uint16), ('scan', c.c_uint16),
                    ('flags', c.c_uint32), ('time', c.c_uint32), ('extra', ptr)]

    class Mouse(c.Structure):
        _fields_ = [('dx', c.c_int32), ('dy', c.c_int32), ('data', c.c_uint32),
                    ('flags', c.c_uint32), ('time', c.c_uint32), ('extra', ptr)]

    class Hardware(c.Structure):
        _fields_ = [('msg', c.c_uint32), ('low', c.c_uint16), ('high', c.c_uint16)]

    class Payload(c.Union):
        _fields_ = [('keyboard', Keyboard), ('mouse', Mouse), ('hardware', Hardware)]

    class Input(c.Structure):
        _fields_ = [('kind', c.c_uint32), ('payload', Payload)]

    return Input

Input = input_layout(c.c_size_t)
if c.sizeof(Input) != (40 if c.sizeof(c.c_void_p) == 8 else 28):
    sys.exit('Unsupported Windows input layout.')

def keyboard_event(scan, extended, pressed):
    event = Input()
    event.kind = 1
    event.payload.keyboard.scan = scan
    event.payload.keyboard.flags = 8 | int(extended) | (0 if pressed else 2)
    return event

if not TEST:
    if os.name != 'nt':
        sys.exit('Run on Windows, or use --test for a dry run.')
    user = c.WinDLL('user32', use_last_error=True)
    user.GetForegroundWindow.restype = c.c_void_p
    user.GetWindowTextW.argtypes = [c.c_void_p, c.c_wchar_p, c.c_int]
    user.SendInput.argtypes = [c.c_uint32, c.POINTER(Input), c.c_int]
    user.SendInput.restype = c.c_uint32

def active():
    if TEST:
        return True
    title = c.create_unicode_buffer(512)
    user.GetWindowTextW(user.GetForegroundWindow(), title, len(title))
    return 'hillclimb' in ''.join(title.value.lower().split())

def apply(mask):
    global held
    with lock:
        if stopping:
            mask = 0
        for i,(scan,extended) in enumerate(keys):
            bit = 1 << i
            if (held ^ mask) & bit:
                if TEST:
                    print('DOWN' if mask & bit else 'UP',i,flush=True)
                else:
                    event = keyboard_event(scan, extended, mask & bit)
                    if user.SendInput(1,c.byref(event),c.sizeof(event)) != 1:
                        continue
                held ^= bit
        return held == mask

# Only these taps are permitted, and only in the game.
taps = dict(enter=(0x1c,False),
            up=(72,True), down=(80,True),
            left=(75,True), right=(77,True))

def tap(name):
    scan, extended = taps[name]
    with lock:
        if stopping or held or not active():
            return False
        if TEST:
            print('TAP', name, flush=True)
            return True
        def send(pressed):
            event = keyboard_event(scan, extended, pressed)
            return user.SendInput(1,c.byref(event),c.sizeof(event)) == 1
        if not send(True):
            return False
        try:
            time.sleep(0.125 if name == 'enter' else 0.085)
        finally:
            released = send(False) or send(False)
        return released

def handle(ws):
    if not busy.acquire(False):
        ws.close(4001,'Already paired')
        return
    try:
        print('Phone connected', flush=True)
        ready = False
        previous = None
        last_tap = 0
        while not stopping:
            try:
                msg = ws.recv(timeout=0.55)
            except TimeoutError:
                apply(0)
                break
            if not isinstance(msg,str):
                break
            focus = active()
            ready = focus and (ready or msg == '0')
            if msg in taps:
                ok = apply(0)
                now = time.monotonic()
                if ok and ready and now-last_tap >= 0.15:
                    ok = tap(msg)
                    last_tap = now
                    if ok:
                        ws.send('sent:'+msg)
            elif msg in ('0','1','2','3'):
                ok = apply(int(msg) if ready else 0)
            else:
                break
            status = ('blocked' if not ok else 'live' if ready else
                      'release' if focus else 'focus')
            if status != previous:
                ws.send(status)
                previous = status
    except ConnectionClosed:
        pass
    finally:
        apply(0)
        busy.release()
        print('Phone disconnected',flush=True)

def addresses():
    ips = []
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
        try:
            s.connect(('192.0.2.1',80))  # Route lookup only.
            ips.append(s.getsockname()[0])
        except OSError:
            pass
    try:
        ips.extend(socket.gethostbyname_ex(socket.gethostname())[2])
    except OSError:
        pass
    return [x for x in dict.fromkeys(ips) if ipaddress.ip_address(x).is_private
            and not x.startswith(('127.','169.254.','0.'))]

def request(ws,r):
    if r.headers.get_all('Host') not in [[h] for h in hosts]:
        return ws.respond(HTTPStatus.FORBIDDEN,'Invalid host')
    if r.path == '/':
        response = ws.respond(HTTPStatus.OK,PAGE)
        del response.headers['Content-Type']
        response.headers['Content-Type'] = 'text/html; charset=utf-8'
        response.headers['Cache-Control'] = 'no-store'
        response.headers['Content-Security-Policy'] = "frame-ancestors 'none'"
        return response
    if r.path != '/play/'+TOKEN or r.headers.get_all('Origin') != ['http://'+r.headers['Host']]:
        return ws.respond(HTTPStatus.FORBIDDEN,'Scan the current QR code.')
    return None

def card(h):
    url = 'http://'+h+'/#'+TOKEN
    print(url,flush=True)
    qr = qrcode.QRCode(border=4)
    qr.add_data(url)
    grid = qr.get_matrix()
    path = ''.join(f'M{x} {y}h1v1h-1z' for y,row in enumerate(grid)
                   for x,b in enumerate(row) if b)
    return f'''<article><svg width="260" height="260" viewBox="0 0 {len(grid)} {len(grid)}"
      shape-rendering="crispEdges" style="background:white"><path d="{path}"/></svg>
      <h2>{h}</h2><code>{url}</code></article>'''

class Dashboard(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def do_GET(self):
        if self.headers.get('Host') != local or self.path != '/':
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Frame-Options','DENY')
        self.end_headers()
        self.wfile.write(dashboard.encode())

if __name__ == '__main__':
    print('PedalPad v4 | Close other copies before pairing. Use the new QR code.')
    hosts = [f'{ip}:{PORT}' for ip in addresses()]
    if TEST:
        hosts.insert(0,f'127.0.0.1:{PORT}')
    if not hosts:
        sys.exit('Connect to your home Wi-Fi and restart PedalPad.')
    with serve(handle,'0.0.0.0',PORT,process_request=request,compression=None,
               max_size=64,close_timeout=0.4,open_timeout=4) as server:
        with ThreadingHTTPServer(('127.0.0.1',0),Dashboard) as dash:
            local = '127.0.0.1:'+str(dash.server_port)
            dashboard = """<!doctype html><meta charset=utf-8><title>PedalPad | Pair</title>
            <style>body{background:#101621;color:#eef3fc;font:18px system-ui;text-align:center;margin:5vh auto}
            b{color:#68eac2;letter-spacing:3px}article{display:inline-block;background:#202a39;
            margin:12px;padding:24px;border-radius:24px}code{font-size:13px;color:#b2c8e2}</style>
            <b>PEDALPAD 4 / WINDOWS</b><h1>Scan with your phone</h1>
            Use the same home Wi-Fi. Try the first code, then open Hill Climb Racing on your laptop.
            <div>""" + ''.join(map(card,hosts)) + """</div>
            Use the arrows to navigate. The middle button sends Enter.<br>Keep the terminal open while you play. Press Ctrl+C there to stop.<br>
            Keep these pairing links private. Restarting changes the code."""
            threading.Thread(target=dash.serve_forever,daemon=True).start()
            print('Pairing page: http://'+local+'  |  Ctrl+C to stop',flush=True)
            if not TEST:
                webbrowser.open('http://'+local)
            try:
                threading.Thread(target=server.serve_forever,daemon=True).start()
                while True:
                    time.sleep(0.2)
            except KeyboardInterrupt:
                pass
            finally:
                stopping = True
                apply(0)
                dash.shutdown()
