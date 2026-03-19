# ============================================
#  INSTAGRAM COMMENT BOT - TURBO MODE
#  REST BYPASS + UA ROTATION (1334 agents)
#  NO instagrapi, NO pydantic, NO Pillow
# ============================================

from flask import Flask, render_template_string, redirect, jsonify
import urllib.request
import urllib.parse
import urllib.error
import http.cookiejar
import json
import re
import time
import os
import threading
import ssl
import gzip
import io
import random
from datetime import datetime

app = Flask(__name__)

# ==========================================
#  CONFIG
# ==========================================
USERNAME = "hey_abhi_9292"
PASSWORD = "8082119076"
REEL_URL = "https://www.instagram.com/reel/DV5XgV0jkrD/"
BASE_TEXT = "I am winner"
UA_FILE  = "user.txt"

# ==========================================
#  SPEED MODES
# ==========================================
MODES = {
    'TURBO': {
        'name': '🚀 TURBO (No Rest)',
        'burst_min': 50, 'burst_max': 100,     # Huge bursts
        'delay_min': 0.3, 'delay_max': 1.0,    # Ultra fast
        'rest_min': 0, 'rest_max': 0,           # NO REST
        'rate_wait_min': 10, 'rate_wait_max': 25,
        'block_wait_min': 30, 'block_wait_max': 60,
    },
    'FAST': {
        'name': '⚡ FAST (Minimal Rest)',
        'burst_min': 25, 'burst_max': 50,
        'delay_min': 0.5, 'delay_max': 1.5,
        'rest_min': 1, 'rest_max': 3,           # 1-3 sec only
        'rate_wait_min': 15, 'rate_wait_max': 35,
        'block_wait_min': 45, 'block_wait_max': 90,
    },
    'AGGRESSIVE': {
        'name': '🔥 AGGRESSIVE',
        'burst_min': 15, 'burst_max': 30,
        'delay_min': 0.8, 'delay_max': 2.0,
        'rest_min': 2, 'rest_max': 5,
        'rate_wait_min': 20, 'rate_wait_max': 40,
        'block_wait_min': 60, 'block_wait_max': 120,
    },
    'SAFE': {
        'name': '🛡️ SAFE (Anti-Block)',
        'burst_min': 5, 'burst_max': 10,
        'delay_min': 2.0, 'delay_max': 4.0,
        'rest_min': 10, 'rest_max': 25,
        'rate_wait_min': 60, 'rate_wait_max': 120,
        'block_wait_min': 300, 'block_wait_max': 600,
    },
}


# ==========================================
#  USER-AGENT MANAGER
# ==========================================
class UAManager:
    FALLBACK = [
        'Mozilla/5.0 (Linux; Android 10; SM-A982) AppleWebKit/537.36 Chrome/94.0.4747.12 Mobile Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/121.0.0.0 Safari/537.36',
        'Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 Safari/604.1',
    ]
    
    def __init__(self, filepath=UA_FILE):
        self.agents = []
        self.index = 0
        self.lock = threading.Lock()
        self.use_count = {}
        self.total_rotations = 0
        self.filepath = filepath
        self.load()
    
    def load(self):
        loaded = []
        try:
            if os.path.exists(self.filepath):
                with open(self.filepath, 'r', encoding='utf-8') as f:
                    for line in f:
                        ua = line.strip().strip("'\"").rstrip(',').strip()
                        if ua and not ua.startswith('#') and len(ua) > 20:
                            loaded.append(ua)
                if loaded:
                    print(f"[📂] Loaded {len(loaded)} User-Agents from {self.filepath}")
        except Exception as e:
            print(f"[❌] UA file error: {e}")
        
        if not loaded:
            loaded = self.FALLBACK[:]
        
        random.shuffle(loaded)
        self.agents = loaded
        self.use_count = {ua: 0 for ua in self.agents}
    
    def get(self):
        with self.lock:
            if not self.agents:
                return self.FALLBACK[0]
            ua = self.agents[self.index % len(self.agents)]
            self.index += 1
            self.total_rotations += 1
            self.use_count[ua] = self.use_count.get(ua, 0) + 1
            if self.index >= len(self.agents):
                self.index = 0
                random.shuffle(self.agents)
            return ua
    
    def get_random(self):
        with self.lock:
            ua = random.choice(self.agents) if self.agents else self.FALLBACK[0]
            self.total_rotations += 1
            self.use_count[ua] = self.use_count.get(ua, 0) + 1
            return ua
    
    def get_least_used(self):
        with self.lock:
            if not self.agents:
                return self.FALLBACK[0]
            ua = min(self.agents, key=lambda x: self.use_count.get(x, 0))
            self.total_rotations += 1
            self.use_count[ua] = self.use_count.get(ua, 0) + 1
            return ua
    
    def stats(self):
        return {
            'total_agents': len(self.agents),
            'total_rotations': self.total_rotations,
        }
    
    def reload(self):
        self.load()

ua_mgr = UAManager()


# ==========================================
#  TEXT GENERATOR
# ==========================================
class TextGen:
    EMOJIS = ['🔥','💯','⚡','✨','🏆','👑','💪','🚀','🎯','🥇',
              '😎','🤩','🙌','👏','🎉','💥','⭐','🌟','💫','🤘',
              '🎊','👍','✅','🙏','❤️','💎','🫡','🤝','😍','🤑',
              '🎶','🌈','☀️','🍀','🦁','🐯','💰','🎁','🌺','🔱']
    
    TEXTS = [
        "I am winner", "I'm winner", "i am winner",
        "I AM WINNER", "I am a winner", "Winner here",
        "I am the winner", "Im winner", "I am winnerr",
        "I am winner bro", "Yes I am winner",
        "I'm the winner", "winner is me",
        "I am Winner", "i Am Winner", "I m winner",
        "I am winnner", "i am winnner", "I AM A WINNER",
        "I am d winner", "Am winner", "Me winner",
        "Main winner hu", "I'm a winner", "WINNER",
    ]
    
    INV = ['\u200b','\u200c','\u200d','\u2060','\ufeff']
    
    @staticmethod
    def make():
        text = random.choice(TextGen.TEXTS)
        e1 = random.choice(TextGen.EMOJIS)
        e2 = random.choice(TextGen.EMOJIS)
        while e2 == e1:
            e2 = random.choice(TextGen.EMOJIS)
        inv = random.choice(TextGen.INV)
        m = random.randint(1, 15)
        if m == 1:   return f"{e1} {text} {e2}"
        elif m == 2: return f"{text} {e1}"
        elif m == 3: return f"{e1}{e2} {text}"
        elif m == 4: return f"{text}{inv}{e1}"
        elif m == 5: return f"{inv}{text} {e1}{e2}"
        elif m == 6:
            d = random.choice(['.','..','...','!','!!','~','!!!',' !'])
            return f"{text}{d} {e1}"
        elif m == 7:
            r = ''.join(c.upper() if random.random() > 0.5 else c.lower() for c in text)
            return f"{r} {e1}"
        elif m == 8:
            p = random.choice(['Yes','Bro','Yeah','Yo','Hey','Aye','Yess','Haan',''])
            return f"{p} {text} {e1}".strip()
        elif m == 9:  return f"{e1}{inv}{text}{inv}{e2}"
        elif m == 10:
            n = random.randint(1, 999)
            return f"{text} {e1} #{n}"
        elif m == 11:
            spaces = ' ' * random.randint(1, 3)
            return f"{e1}{spaces}{text}{spaces}{e2}"
        elif m == 12:
            e3 = random.choice(TextGen.EMOJIS)
            return f"{e1}{e2}{e3} {text}"
        elif m == 13:
            return f"{text} {e1}{e1}"
        elif m == 14:
            inv2 = random.choice(TextGen.INV)
            return f"{inv}{e1}{inv2}{text}{inv}{e2}"
        else:
            return f"{''.join(random.sample(TextGen.EMOJIS,3))} {text}"


# ==========================================
#  INSTAGRAM API CLIENT
# ==========================================
class InstaAPI:
    def __init__(self):
        self.cookies = http.cookiejar.MozillaCookieJar()
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self.cookies),
            urllib.request.HTTPSHandler(context=ctx)
        )
        self.csrf = ''
        self.uid = ''
        self.logged_in = False
        self.current_ua = ua_mgr.get()
    
    def _rotate_ua(self):
        self.current_ua = ua_mgr.get_random()
        return self.current_ua
    
    def _dec(self, resp):
        data = resp.read()
        if resp.headers.get('Content-Encoding', '') == 'gzip':
            try: data = gzip.GzipFile(fileobj=io.BytesIO(data)).read()
            except: pass
        return data.decode('utf-8', errors='ignore')
    
    def _get(self, url, h=None):
        headers = {
            'User-Agent': self.current_ua,
            'Accept': 'text/html,application/xhtml+xml,*/*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        }
        if h: headers.update(h)
        req = urllib.request.Request(url, headers=headers)
        try:
            return self._dec(self.opener.open(req, timeout=12))
        except urllib.error.HTTPError as e:
            try: return self._dec(e)
            except: return ''
        except: return ''
    
    def _post(self, url, data, h=None):
        self._rotate_ua()
        headers = {
            'User-Agent': self.current_ua,
            'Accept': '*/*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate',
            'Content-Type': 'application/x-www-form-urlencoded',
            'Origin': 'https://www.instagram.com',
            'Referer': 'https://www.instagram.com/',
            'X-CSRFToken': self.csrf,
            'X-Requested-With': 'XMLHttpRequest',
            'X-IG-App-ID': '936619743392459',
            'X-Instagram-AJAX': '1',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-origin',
        }
        if h: headers.update(h)
        body = urllib.parse.urlencode(data).encode()
        req = urllib.request.Request(url, data=body, headers=headers)
        try:
            resp = self.opener.open(req, timeout=12)
            return self._dec(resp), resp.getcode()
        except urllib.error.HTTPError as e:
            try: b = self._dec(e)
            except: b = ''
            return b, e.code
        except Exception as ex:
            return str(ex), 0
    
    def _sync_csrf(self):
        for c in self.cookies:
            if c.name == 'csrftoken':
                self.csrf = c.value
    
    def login(self, user, pwd):
        self._get('https://www.instagram.com/')
        self._sync_csrf()
        time.sleep(1)
        self._get('https://www.instagram.com/accounts/login/')
        self._sync_csrf()
        time.sleep(1)
        
        if not self.csrf:
            r = self._get('https://www.instagram.com/data/shared_data/')
            self._sync_csrf()
            if not self.csrf and r:
                try: self.csrf = json.loads(r).get('config',{}).get('csrf_token','')
                except: pass
        
        if not self.csrf:
            return False, "CSRF token nahi mila"
        
        ts = int(time.time())
        login_data = {
            'username': user,
            'enc_password': f'#PWD_INSTAGRAM_BROWSER:0:{ts}:{pwd}',
            'queryParams': '{}',
            'optIntoOneTap': 'false',
            'stopDeletionNonce': '',
            'trustedDeviceRecords': '{}',
        }
        
        resp, code = self._post('https://www.instagram.com/accounts/login/ajax/', login_data)
        
        if not resp: return False, f"Empty response (HTTP {code})"
        if resp.strip().startswith('<'): return False, "HTML response - blocked"
        
        try: result = json.loads(resp)
        except: return False, f"Invalid JSON: {resp[:100]}"
        
        self._sync_csrf()
        
        if result.get('authenticated'):
            self.logged_in = True
            self.uid = str(result.get('userId',''))
            return True, "Login successful!"
        if result.get('two_factor_required'):
            return False, "2FA - Session ID use karo"
        if result.get('checkpoint_url'):
            return False, "Checkpoint - App me verify karo"
        
        return False, f"Login failed: {result.get('message', str(result)[:80])}"
    
    def login_session_id(self, sid):
        ck = http.cookiejar.Cookie(
            version=0, name='sessionid', value=sid,
            port=None, port_specified=False,
            domain='.instagram.com', domain_specified=True,
            domain_initial_dot=True, path='/', path_specified=True,
            secure=True, expires=int(time.time())+86400*90,
            discard=False, comment=None, comment_url=None,
            rest={'HttpOnly': None}, rfc2109=False
        )
        self.cookies.set_cookie(ck)
        self._get('https://www.instagram.com/')
        self._sync_csrf()
        time.sleep(1)
        
        r = self._get('https://www.instagram.com/api/v1/accounts/edit/web_form_data/', {
            'X-CSRFToken': self.csrf,
            'X-IG-App-ID': '936619743392459',
            'X-Requested-With': 'XMLHttpRequest',
        })
        
        if r and 'form_data' in r:
            self.logged_in = True
            try: self.uid = json.loads(r).get('form_data',{}).get('username','')
            except: pass
            return True, "Session ID login successful!"
        return False, "Session ID invalid/expired"
    
    def comment(self, media_id, text):
        self._sync_csrf()
        url1 = f'https://www.instagram.com/api/v1/web/comments/{media_id}/add/'
        resp, code = self._post(url1, {'comment_text': text})
        
        if not resp or resp.strip() == '':
            url2 = f'https://www.instagram.com/web/comments/{media_id}/add/'
            resp, code = self._post(url2, {'comment_text': text})
        
        if not resp: return False, f"Empty (HTTP {code})", code
        if resp.strip().startswith('<'): return False, "Session expired", code
        
        try: r = json.loads(resp)
        except:
            if '"status":"ok"' in resp: return True, "OK", 200
            return False, f"Parse err: {resp[:60]}", code
        
        if r.get('status') == 'ok': return True, "OK", 200
        return False, r.get('message', str(r)[:60]), code


# ==========================================
#  URL → MEDIA ID
# ==========================================
def url_to_media_id(url):
    patterns = [
        r'instagram\.com/reel/([A-Za-z0-9_-]+)',
        r'instagram\.com/p/([A-Za-z0-9_-]+)',
        r'instagram\.com/reels/([A-Za-z0-9_-]+)',
    ]
    sc = None
    for p in patterns:
        m = re.search(p, url)
        if m:
            sc = m.group(1)
            break
    if not sc: return None, None
    
    alpha = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'
    mid = 0
    for ch in sc:
        mid = mid * 64 + alpha.index(ch)
    return str(mid), sc


# ==========================================
#  BOT ENGINE - REST BYPASS + TURBO
# ==========================================
class Bot:
    def __init__(self):
        self.api = InstaAPI()
        self.running = False
        self.thread = None
        self.media_id = None
        self.shortcode = None
        
        # Counters
        self.s = 0
        self.f = 0
        self.t = 0
        self.burst = 0
        self.status = "⏹️ STOPPED"
        self.last_c = "-"
        self.last_e = "-"
        self.last_ua = "-"
        self.started = "-"
        self.speed = "0/min"
        self.times = []
        self.cps = "0"  # comments per second
        
        # MODE - Default TURBO (no rest)
        self.mode = 'TURBO'
        self.no_rest = True  # REST BYPASS FLAG
    
    def set_mode(self, mode):
        if mode in MODES:
            self.mode = mode
            self.no_rest = (mode == 'TURBO')
            print(f"[⚙️] Mode: {MODES[mode]['name']}")
            return True
        return False
    
    def get_mode_config(self):
        return MODES.get(self.mode, MODES['TURBO'])
    
    def do_login(self):
        self.status = "🔐 LOGGING IN..."
        print(f"[🔐] Login: @{USERNAME}")
        
        ok, msg = self.api.login(USERNAME, PASSWORD)
        if ok:
            self.status = "✅ LOGGED IN"
            self.last_e = "-"
            mid, sc = url_to_media_id(REEL_URL)
            if mid:
                self.media_id = mid
                self.shortcode = sc
                return True
            self.status = "❌ INVALID URL"
            return False
        
        self.status = "❌ LOGIN FAILED"
        self.last_e = msg
        if 'checkpoint' in msg.lower() or '2fa' in msg.lower():
            self.status = "⚠️ NEED SESSION ID"
        return False
    
    def do_session_login(self, sid):
        self.status = "🔐 SESSION LOGIN..."
        self.api = InstaAPI()
        ok, msg = self.api.login_session_id(sid)
        if ok:
            self.status = "✅ LOGGED IN (Session)"
            self.last_e = "-"
            mid, sc = url_to_media_id(REEL_URL)
            if mid:
                self.media_id = mid
                self.shortcode = sc
                return True
        self.status = "❌ SESSION FAILED"
        self.last_e = msg
        return False
    
    def worker(self):
        """
        🚀 TURBO WORKER - REST BYPASS
        With 1334 UAs, no need for long rests
        Each comment = different user-agent = different fingerprint
        """
        cfg = self.get_mode_config()
        consecutive_ok = 0
        consecutive_fail = 0
        start_time = time.time()
        
        print(f"[🚀] WORKER STARTED | Mode: {MODES[self.mode]['name']}")
        print(f"[🎭] UA Pool: {len(ua_mgr.agents)} | REST: {'OFF' if self.no_rest else 'ON'}")
        
        while self.running:
            try:
                self.burst += 1
                cfg = self.get_mode_config()  # Re-read in case mode changed
                
                bc = random.randint(cfg['burst_min'], cfg['burst_max'])
                mode_name = MODES[self.mode]['name']
                self.status = f"🟢 {mode_name} | Burst #{self.burst} ({bc}x)"
                
                # ===== BURST LOOP =====
                for i in range(bc):
                    if not self.running:
                        break
                    
                    txt = TextGen.make()
                    self.last_c = txt
                    self.last_ua = self.api.current_ua[:55] + "..."
                    
                    try:
                        ok, msg, code = self.api.comment(self.media_id, txt)
                        self.t += 1
                        
                        if ok:
                            self.s += 1
                            self.last_e = "-"
                            self.times.append(time.time())
                            consecutive_ok += 1
                            consecutive_fail = 0
                            
                            print(f"[✅] #{self.s} | {txt[:30]} | UA#{ua_mgr.total_rotations}")
                        
                        else:
                            self.f += 1
                            self.last_e = msg
                            consecutive_fail += 1
                            consecutive_ok = 0
                            
                            ml = msg.lower()
                            print(f"[❌] {msg[:40]}")
                            
                            # RATE LIMIT - SHORT WAIT (UA rotation helps)
                            if code == 429 or 'rate' in ml or 'limit' in ml or 'wait' in ml:
                                w = random.uniform(cfg['rate_wait_min'], cfg['rate_wait_max'])
                                self.status = f"⏸️ RATE LIMIT ({w:.0f}s) - switching UAs"
                                print(f"[⏸️] Rate limit {w:.0f}s")
                                
                                # During wait, keep rotating UA
                                for _ in range(int(w)):
                                    if not self.running: break
                                    ua_mgr.get_random()  # rotate even during wait
                                    time.sleep(1)
                                consecutive_fail = 0
                                break
                            
                            # BLOCK - Medium wait
                            elif 'block' in ml or 'spam' in ml or 'feedback' in ml:
                                w = random.uniform(cfg['block_wait_min'], cfg['block_wait_max'])
                                self.status = f"🚫 BLOCKED ({w:.0f}s)"
                                print(f"[🚫] Block {w:.0f}s")
                                time.sleep(w)
                                consecutive_fail = 0
                                break
                            
                            # SESSION EXPIRED
                            elif 'login' in ml or 'session' in ml or code == 401:
                                self.status = "🔒 RE-LOGIN..."
                                self.do_login()
                                break
                            
                            # TOO MANY FAILS
                            elif consecutive_fail >= 8:
                                w = random.uniform(15, 30)
                                self.status = f"⚠️ {consecutive_fail} FAILS ({w:.0f}s)"
                                time.sleep(w)
                                consecutive_fail = 0
                                break
                            
                            else:
                                time.sleep(0.5)
                                continue
                    
                    except Exception as e:
                        self.f += 1
                        self.t += 1
                        self.last_e = str(e)[:60]
                        time.sleep(1)
                    
                    # ===== SPEED CALCULATION =====
                    now = time.time()
                    self.times = [x for x in self.times if now - x < 60]
                    self.speed = f"{len(self.times)}/min"
                    
                    elapsed = now - start_time
                    if elapsed > 0:
                        self.cps = f"{self.s/elapsed:.1f}/s" if elapsed < 300 else f"{self.s/(elapsed/60):.1f}/min"
                    
                    # ===== DELAY (Mode-based) =====
                    if consecutive_ok > 20:
                        # ULTRA FAST when everything working
                        d = random.uniform(cfg['delay_min'] * 0.5, cfg['delay_min'])
                    elif consecutive_ok > 10:
                        d = random.uniform(cfg['delay_min'], cfg['delay_max'] * 0.7)
                    elif consecutive_ok > 3:
                        d = random.uniform(cfg['delay_min'], cfg['delay_max'])
                    else:
                        d = random.uniform(cfg['delay_max'], cfg['delay_max'] * 1.5)
                    
                    time.sleep(d)
                
                # ===== REST BETWEEN BURSTS =====
                if self.running:
                    if self.no_rest or cfg['rest_max'] == 0:
                        # 🚀 NO REST - BYPASS! Just continue
                        # Tiny micro-pause only (0.1s)
                        self.status = f"🚀 {mode_name} | No Rest | #{self.burst+1} next..."
                        time.sleep(0.1)
                    else:
                        rest = random.uniform(cfg['rest_min'], cfg['rest_max'])
                        if rest > 0:
                            self.status = f"😴 Rest ({rest:.0f}s) | {mode_name}"
                            time.sleep(rest)
                
            except Exception as e:
                self.last_e = str(e)[:60]
                time.sleep(2)
        
        self.status = "⏹️ STOPPED"
    
    def start(self):
        if not self.api.logged_in:
            if not self.do_login():
                return False
        if self.running:
            return True
        self.running = True
        self.started = datetime.now().strftime("%H:%M:%S")
        self.thread = threading.Thread(target=self.worker, daemon=True)
        self.thread.start()
        return True
    
    def stop(self):
        self.running = False

bot = Bot()


# ==========================================
#  DASHBOARD
# ==========================================
PAGE = """<!DOCTYPE html>
<html>
<head>
<title>🚀 TURBO Comment Bot</title>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="refresh" content="3">
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Segoe UI',sans-serif;background:linear-gradient(135deg,#0f0c29,#302b63,#24243e);color:#fff;min-height:100vh;padding:12px}
.box{max-width:780px;margin:10px auto;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.1);border-radius:18px;padding:20px;backdrop-filter:blur(10px)}
h1{text-align:center;font-size:1.5em;margin-bottom:3px}
.sub{text-align:center;opacity:.5;margin-bottom:16px;font-size:.82em}
.sr{display:flex;justify-content:space-between;align-items:center;background:rgba(0,0,0,.3);padding:10px 16px;border-radius:10px;margin-bottom:14px;flex-wrap:wrap;gap:8px}
.bd{padding:5px 14px;border-radius:18px;font-weight:bold;font-size:.78em;white-space:nowrap}
.bg1{background:#00b894}.bg2{background:#d63031}.bg3{background:#fdcb6e;color:#2d3436}.bg4{background:#0984e3}.bg5{background:#6c5ce7}
.bgt{background:linear-gradient(135deg,#e74c3c,#f39c12);animation:pulse 1s infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.7}}
.g{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-bottom:14px}
.c{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.06);padding:12px 8px;border-radius:12px;text-align:center}
.c .n{font-size:1.6em;font-weight:bold;color:#ffd700}
.c .l{font-size:.68em;opacity:.6;margin-top:2px}

/* MODE BUTTONS */
.modes{display:flex;gap:6px;justify-content:center;flex-wrap:wrap;margin:14px 0;padding:12px;background:rgba(0,0,0,.3);border-radius:12px}
.modes a{padding:8px 14px;border-radius:15px;font-size:.78em;font-weight:bold;text-decoration:none;color:#fff;border:2px solid transparent;transition:all .2s}
.modes a:hover{transform:scale(1.05)}
.modes a.active{border-color:#ffd700;box-shadow:0 0 12px rgba(255,215,0,.4)}
.m-turbo{background:linear-gradient(135deg,#e74c3c,#c0392b)}
.m-fast{background:linear-gradient(135deg,#e67e22,#d35400)}
.m-aggr{background:linear-gradient(135deg,#f39c12,#e74c3c)}
.m-safe{background:linear-gradient(135deg,#27ae60,#2ecc71)}

.btns{display:flex;gap:10px;justify-content:center;margin:16px 0;flex-wrap:wrap}
.btn{padding:12px 26px;border:none;border-radius:22px;font-size:.92em;font-weight:bold;cursor:pointer;color:#fff;text-decoration:none;transition:all .2s}
.btn:hover{opacity:.85;transform:scale(1.03)}
.b1{background:linear-gradient(135deg,#00b894,#00cec9)}
.b2{background:linear-gradient(135deg,#d63031,#e17055)}
.b3{background:linear-gradient(135deg,#0984e3,#6c5ce7)}

.ua-box{background:rgba(0,200,100,.06);border:1px solid rgba(0,200,100,.15);padding:12px;border-radius:10px;margin:12px 0}
.ua-box h3{color:#00b894;margin-bottom:6px;font-size:.88em}
.ua-bar{background:rgba(0,0,0,.3);padding:5px 8px;border-radius:5px;font-family:monospace;font-size:.65em;color:#ffd700;margin:4px 0;word-break:break-all;max-height:40px;overflow:hidden}

.info{background:rgba(0,0,0,.25);padding:12px;border-radius:10px;font-family:monospace;font-size:.75em;line-height:1.8}
.info .k{opacity:.6;display:inline-block;min-width:125px}
.info .v{color:#ffd700;word-break:break-all}.err{color:#ff7675}

.sid-box{background:rgba(0,0,0,.3);padding:12px;border-radius:10px;margin:12px 0}
.sid-box input{width:100%;padding:9px;border-radius:8px;border:1px solid rgba(255,255,255,.15);background:rgba(255,255,255,.08);color:#fff;font-size:.85em;margin:6px 0}
.sid-box .guide{font-size:.7em;opacity:.5;line-height:1.5}

.speed-badge{background:linear-gradient(135deg,#f39c12,#e74c3c);padding:3px 10px;border-radius:10px;font-size:.72em;font-weight:bold;display:inline-block;margin-left:8px}
.foot{text-align:center;margin-top:12px;opacity:.3;font-size:.68em}

@media(max-width:550px){.g{grid-template-columns:repeat(2,1fr)}.btns,.modes{flex-direction:column;align-items:center}}
</style>
</head>
<body>
<div class="box">
<h1>🚀 Instagram TURBO Bot</h1>
<div class="sub">REST BYPASS ON | 1334 User-Agents | Zero Limits</div>

<div class="sr">
<span>Status:</span>
<span class="bd {% if 'TURBO' in st %}bgt{% elif 'RUNNING' in st or '🟢' in st %}bg1{% elif 'STOP' in st %}bg2{% elif 'REST' in st or '⏸' in st %}bg3{% elif 'LOGIN' in st %}bg4{% else %}bg5{% endif %}">{{st}}</span>
{% if spd != '0/min' %}<span class="speed-badge">{{spd}}</span>{% endif %}
</div>

<div class="g">
<div class="c"><div class="n" style="color:#00b894">{{s}}</div><div class="l">✅ Success</div></div>
<div class="c"><div class="n" style="color:#d63031">{{f}}</div><div class="l">❌ Failed</div></div>
<div class="c"><div class="n">{{t}}</div><div class="l">📝 Total</div></div>
<div class="c"><div class="n" style="color:#e74c3c">{{spd}}</div><div class="l">⚡ Speed</div></div>
<div class="c"><div class="n">{{burst}}</div><div class="l">🔄 Burst</div></div>
<div class="c"><div class="n" style="color:#e67e22">{{ua_pool}}</div><div class="l">🎭 UAs</div></div>
<div class="c"><div class="n">{{ua_rot}}</div><div class="l">🔀 Rotated</div></div>
<div class="c"><div class="n">{{started}}</div><div class="l">⏱️ Since</div></div>
</div>

<!-- SPEED MODE SELECTOR -->
<div class="modes">
<span style="opacity:.7;align-self:center;font-size:.8em;margin-right:6px">⚙️ MODE:</span>
<a href="/mode/TURBO" class="m-turbo {% if mode=='TURBO' %}active{% endif %}">🚀 TURBO</a>
<a href="/mode/FAST" class="m-fast {% if mode=='FAST' %}active{% endif %}">⚡ FAST</a>
<a href="/mode/AGGRESSIVE" class="m-aggr {% if mode=='AGGRESSIVE' %}active{% endif %}">🔥 AGGRO</a>
<a href="/mode/SAFE" class="m-safe {% if mode=='SAFE' %}active{% endif %}">🛡️ SAFE</a>
</div>

<div class="btns">
<a href="/login" class="btn b3">🔐 LOGIN</a>
<a href="/start" class="btn b1">▶️ START</a>
<a href="/stop" class="btn b2">⏹️ STOP</a>
</div>

<div class="ua-box">
<h3>🎭 UA Rotation Engine — {{ua_pool}} Agents Loaded</h3>
<div>Rotations: <b>{{ua_rot}}</b> | Mode: <b>Random Pick</b> | REST: <b>{{'❌ BYPASSED' if no_rest else '✅ Active'}}</b></div>
<div class="ua-bar">→ {{last_ua}}</div>
<a href="/reload_ua" style="color:#00b894;font-size:.75em">🔄 Reload user.txt</a>
</div>

<div class="sid-box">
<b>🔑 Session ID Login:</b>
<form action="/session_login" method="POST">
<input name="sid" placeholder="Session ID paste karo..." required>
<button type="submit" class="btn b3" style="width:100%;margin-top:4px;padding:10px">🔐 Login</button>
</form>
<div class="guide">Chrome → F12 → Application → Cookies → instagram.com → sessionid</div>
</div>

<div class="info">
<div><span class="k">👤 Account:</span><span class="v">@{{user}}</span></div>
<div><span class="k">🎬 Reel:</span><span class="v">{{reel}}</span></div>
<div><span class="k">💬 Last Sent:</span><span class="v">{{lc}}</span></div>
<div><span class="k">⚠️ Error:</span><span class="v err">{{le}}</span></div>
<div><span class="k">⚙️ Mode:</span><span class="v">{{mode_name}}</span></div>
<div><span class="k">⏱️ Delay:</span><span class="v">{{delay_info}}</span></div>
<div><span class="k">😴 Rest:</span><span class="v">{{'BYPASSED ❌ (0s)' if no_rest else rest_info}}</span></div>
</div>

<div class="foot">🚀 REST BYPASS ON | 🎭 {{ua_pool}} UAs | 🔄 Auto-refresh 3s</div>
</div>
</body>
</html>"""


@app.route('/')
def home():
    cfg = bot.get_mode_config()
    return render_template_string(PAGE,
        st=bot.status, s=bot.s, f=bot.f, t=bot.t,
        spd=bot.speed, burst=bot.burst, started=bot.started,
        user=USERNAME, lc=bot.last_c, le=bot.last_e,
        reel=bot.shortcode or REEL_URL[-20:],
        ua_pool=len(ua_mgr.agents),
        ua_rot=ua_mgr.total_rotations,
        last_ua=bot.last_ua,
        mode=bot.mode,
        mode_name=MODES[bot.mode]['name'],
        no_rest=bot.no_rest,
        delay_info=f"{cfg['delay_min']:.1f}s - {cfg['delay_max']:.1f}s",
        rest_info=f"{cfg['rest_min']}s - {cfg['rest_max']}s")


@app.route('/mode/<m>')
def set_mode(m):
    m = m.upper()
    if bot.set_mode(m):
        pass
    return redirect('/')


@app.route('/login')
def login():
    threading.Thread(target=bot.do_login, daemon=True).start()
    time.sleep(1)
    return redirect('/')


@app.route('/session_login', methods=['POST'])
def session_login():
    from flask import request
    sid = request.form.get('sid','').strip()
    if sid:
        threading.Thread(target=bot.do_session_login, args=(sid,), daemon=True).start()
        time.sleep(2)
    return redirect('/')


@app.route('/start')
def start():
    threading.Thread(target=bot.start, daemon=True).start()
    time.sleep(1)
    return redirect('/')


@app.route('/stop')
def stop():
    bot.stop()
    return redirect('/')


@app.route('/reload_ua')
def reload_ua():
    ua_mgr.reload()
    return redirect('/')


@app.route('/api/stats')
def api_stats():
    return jsonify(
        status=bot.status, success=bot.s, failed=bot.f,
        total=bot.t, speed=bot.speed, burst=bot.burst,
        mode=bot.mode, no_rest=bot.no_rest,
        ua_pool=len(ua_mgr.agents), ua_rotations=ua_mgr.total_rotations,
        last_comment=bot.last_c, last_error=bot.last_e)


if __name__ == '__main__':
    print("=" * 60)
    print("  🚀 INSTAGRAM TURBO COMMENT BOT")
    print(f"  🎭 UAs Loaded: {len(ua_mgr.agents)}")
    print(f"  ⚙️  Mode: {MODES[bot.mode]['name']}")
    print(f"  😴 REST: BYPASSED")
    print("=" * 60)
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)
