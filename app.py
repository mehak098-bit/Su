# ============================================
#  INSTAGRAM COMMENT BOT - PURE PYTHON
#  User-Agent Rotation + Fast Commenting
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
#  USER-AGENT MANAGER (Proxy-Style Rotation)
# ==========================================
class UAManager:
    """
    Loads user agents from user.txt
    Rotates a DIFFERENT one on EVERY single request
    Tracks usage count per agent
    """
    
    # Hardcoded fallback if file missing
    FALLBACK = [
        'Mozilla/5.0 (Linux; Android 10; SM-A982) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/94.0.4747.12 Mobile Safari/537.36',
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.3691.48 Safari/537.36',
        'Mozilla/5.0 (Windows NT 11.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.5383.181 Safari/537.36',
        'Mozilla/5.0 (iPhone; CPU iPhone OS 16_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.0 Mobile Safari/605.1.15',
        'Mozilla/5.0 (Linux; Android 13; Pixel 7 Pro) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.6099.43 Mobile Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 14_2) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15',
        'Mozilla/5.0 (Linux; Android 12; SM-S908B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.5993.65 Mobile Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
        'Mozilla/5.0 (iPad; CPU OS 17_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Mobile/15E148 Safari/604.1',
    ]
    
    def __init__(self, filepath=UA_FILE):
        self.agents = []
        self.index = 0
        self.lock = threading.Lock()
        self.use_count = {}     # track per-agent usage
        self.total_rotations = 0
        self.filepath = filepath
        self.load()
    
    def load(self):
        """Load from user.txt file"""
        loaded = []
        
        try:
            if os.path.exists(self.filepath):
                with open(self.filepath, 'r', encoding='utf-8') as f:
                    for line in f:
                        # Clean the line - remove quotes, commas, whitespace
                        ua = line.strip()
                        # Remove surrounding quotes
                        ua = ua.strip("'\"")
                        # Remove trailing comma
                        ua = ua.rstrip(',').strip()
                        # Skip empties and comments
                        if ua and not ua.startswith('#') and len(ua) > 20:
                            loaded.append(ua)
                
                if loaded:
                    print(f"[📂] Loaded {len(loaded)} User-Agents from {self.filepath}")
                else:
                    print(f"[⚠️] {self.filepath} empty, using fallback")
            else:
                print(f"[⚠️] {self.filepath} not found, creating with defaults...")
                self._create_default_file()
                loaded = self.FALLBACK[:]
        except Exception as e:
            print(f"[❌] UA file error: {e}")
        
        if not loaded:
            loaded = self.FALLBACK[:]
            print(f"[📦] Using {len(loaded)} fallback User-Agents")
        
        # Shuffle on load for randomness
        random.shuffle(loaded)
        self.agents = loaded
        
        # Init usage tracking
        for ua in self.agents:
            self.use_count[ua] = 0
    
    def _create_default_file(self):
        """Create user.txt with big default list"""
        defaults = [
            'Mozilla/5.0 (Linux; Android 10; SM-A982) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/94.0.4747.12 Mobile Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.3691.48 Safari/537.36',
            'Mozilla/5.0 (Windows NT 11.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.5383.181 Safari/537.36',
            'Mozilla/5.0 (iPhone; CPU iPhone OS 16_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.0 Mobile Safari/605.1.15',
            'Mozilla/5.0 (Linux; Android 13; Pixel 7 Pro) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.6099.43 Mobile Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 14_2) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15',
            'Mozilla/5.0 (Linux; Android 12; SM-S908B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.5993.65 Mobile Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
            'Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0',
            'Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1',
            'Mozilla/5.0 (Linux; Android 14; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.6261.43 Mobile Safari/537.36',
            'Mozilla/5.0 (iPad; CPU OS 17_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Mobile/15E148 Safari/604.1',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Linux; Android 11; RMX3085) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.5845.92 Mobile Safari/537.36',
            'Mozilla/5.0 (Linux; Android 13; M2101K6G) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.6045.66 Mobile Safari/537.36',
            'Mozilla/5.0 (Linux; Android 12; V2130) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.5938.60 Mobile Safari/537.36',
            'Mozilla/5.0 (Linux; Android 13; POCO F5) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.6167.143 Mobile Safari/537.36',
            'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.6261.64 Mobile Safari/537.36',
        ]
        try:
            with open(self.filepath, 'w', encoding='utf-8') as f:
                for ua in defaults:
                    f.write(ua + '\n')
            print(f"[✅] Created {self.filepath} with {len(defaults)} agents")
        except:
            pass
    
    def get(self):
        """Get NEXT user-agent (round-robin, never same twice in row)"""
        with self.lock:
            if not self.agents:
                return self.FALLBACK[0]
            
            ua = self.agents[self.index % len(self.agents)]
            self.index += 1
            self.total_rotations += 1
            
            # Track usage
            self.use_count[ua] = self.use_count.get(ua, 0) + 1
            
            # Re-shuffle every full cycle for unpredictability
            if self.index >= len(self.agents):
                self.index = 0
                random.shuffle(self.agents)
            
            return ua
    
    def get_random(self):
        """Get RANDOM user-agent (no pattern)"""
        with self.lock:
            if not self.agents:
                return self.FALLBACK[0]
            ua = random.choice(self.agents)
            self.total_rotations += 1
            self.use_count[ua] = self.use_count.get(ua, 0) + 1
            return ua
    
    def get_least_used(self):
        """Get the LEAST used user-agent (spread evenly)"""
        with self.lock:
            if not self.agents:
                return self.FALLBACK[0]
            ua = min(self.agents, key=lambda x: self.use_count.get(x, 0))
            self.total_rotations += 1
            self.use_count[ua] = self.use_count.get(ua, 0) + 1
            return ua
    
    def stats(self):
        """Return rotation stats"""
        return {
            'total_agents': len(self.agents),
            'total_rotations': self.total_rotations,
            'current_index': self.index,
        }
    
    def reload(self):
        """Hot-reload user.txt without restart"""
        self.load()


# Global UA Manager
ua_mgr = UAManager()


# ==========================================
#  COMMENT TEXT GENERATOR
# ==========================================
class TextGen:
    EMOJIS = ['🔥','💯','⚡','✨','🏆','👑','💪','🚀','🎯','🥇',
              '😎','🤩','🙌','👏','🎉','💥','⭐','🌟','💫','🤘',
              '🎊','👍','✅','🙏','❤️','💎','🫡','🤝','😍','🤑']
    
    TEXTS = [
        "I am winner", "I'm winner", "i am winner",
        "I AM WINNER", "I am a winner", "Winner here",
        "I am the winner", "Im winner", "I am winnerr",
        "I am winner bro", "Yes I am winner",
        "I'm the winner", "winner is me",
        "I am Winner", "i Am Winner", "I m winner",
        "I am winnner", "i am winnner", "I AM A WINNER",
        "I am d winner", "Am winner", "Me winner",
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
        m = random.randint(1, 12)
        if m == 1:   return f"{e1} {text} {e2}"
        elif m == 2: return f"{text} {e1}"
        elif m == 3: return f"{e1}{e2} {text}"
        elif m == 4: return f"{text}{inv}{e1}"
        elif m == 5: return f"{inv}{text} {e1}{e2}"
        elif m == 6:
            d = random.choice(['.','..','...','!','!!','~'])
            return f"{text}{d} {e1}"
        elif m == 7:
            r = ''.join(c.upper() if random.random() > 0.5 else c.lower() for c in text)
            return f"{r} {e1}"
        elif m == 8:
            p = random.choice(['Yes','Bro','Yeah','Yo','Hey','Aye',''])
            return f"{p} {text} {e1}".strip()
        elif m == 9:  return f"{e1}{inv}{text}{inv}{e2}"
        elif m == 10:
            n = random.randint(1, 99)
            return f"{text} {e1} #{n}"
        elif m == 11:
            spaces = ' ' * random.randint(1, 3)
            return f"{e1}{spaces}{text}{spaces}{e2}"
        else:
            e3 = random.choice(TextGen.EMOJIS)
            return f"{e1}{e2}{e3} {text}"


# ==========================================
#  PURE PYTHON INSTAGRAM CLIENT
#  WITH USER-AGENT ROTATION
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
        self.current_ua = ua_mgr.get()  # Initial UA
    
    def _rotate_ua(self):
        """Rotate to a NEW user-agent (called every comment)"""
        self.current_ua = ua_mgr.get_least_used()
        return self.current_ua
    
    def _dec(self, resp):
        data = resp.read()
        if resp.headers.get('Content-Encoding', '') == 'gzip':
            try:
                data = gzip.GzipFile(fileobj=io.BytesIO(data)).read()
            except:
                pass
        return data.decode('utf-8', errors='ignore')
    
    def _get(self, url, h=None):
        headers = {
            'User-Agent': self.current_ua,
            'Accept': 'text/html,application/xhtml+xml,*/*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Sec-Ch-Ua-Platform': '"Windows"',
        }
        if h:
            headers.update(h)
        req = urllib.request.Request(url, headers=headers)
        try:
            resp = self.opener.open(req, timeout=15)
            return self._dec(resp)
        except urllib.error.HTTPError as e:
            try:
                return self._dec(e)
            except:
                return ''
        except:
            return ''
    
    def _post(self, url, data, h=None):
        # ROTATE UA on every POST (every comment = new identity)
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
            'Connection': 'keep-alive',
        }
        if h:
            headers.update(h)
        body = urllib.parse.urlencode(data).encode()
        req = urllib.request.Request(url, data=body, headers=headers)
        try:
            resp = self.opener.open(req, timeout=15)
            return self._dec(resp), resp.getcode()
        except urllib.error.HTTPError as e:
            try:
                b = self._dec(e)
            except:
                b = ''
            return b, e.code
        except Exception as ex:
            return str(ex), 0
    
    def _sync_csrf(self):
        for c in self.cookies:
            if c.name == 'csrftoken':
                self.csrf = c.value
    
    def login(self, user, pwd):
        """Full login flow"""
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
                try:
                    self.csrf = json.loads(r).get('config', {}).get('csrf_token', '')
                except:
                    pass
        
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
        
        if not resp:
            return False, f"Empty response (HTTP {code})"
        if resp.strip().startswith('<'):
            return False, "HTML response - Instagram blocking"
        
        try:
            result = json.loads(resp)
        except:
            return False, f"Invalid JSON: {resp[:100]}"
        
        self._sync_csrf()
        
        if result.get('authenticated'):
            self.logged_in = True
            self.uid = str(result.get('userId', ''))
            return True, "Login successful!"
        if result.get('two_factor_required'):
            return False, "2FA required - Session ID use karo"
        if result.get('checkpoint_url'):
            return False, "Checkpoint - Instagram app me verify karo"
        
        msg = result.get('message', str(result)[:100])
        return False, f"Login failed: {msg}"
    
    def login_session_id(self, sid):
        """Login using session ID from browser"""
        ck = http.cookiejar.Cookie(
            version=0, name='sessionid', value=sid,
            port=None, port_specified=False,
            domain='.instagram.com', domain_specified=True,
            domain_initial_dot=True, path='/', path_specified=True,
            secure=True, expires=int(time.time()) + 86400 * 90,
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
            try:
                self.uid = json.loads(r).get('form_data', {}).get('username', '')
            except:
                pass
            return True, "Session ID login successful!"
        
        return False, "Session ID invalid/expired"
    
    def comment(self, media_id, text):
        """Post a comment - ROTATES UA automatically via _post"""
        self._sync_csrf()
        
        url1 = f'https://www.instagram.com/api/v1/web/comments/{media_id}/add/'
        resp, code = self._post(url1, {'comment_text': text})
        
        if not resp or resp.strip() == '':
            url2 = f'https://www.instagram.com/web/comments/{media_id}/add/'
            resp, code = self._post(url2, {'comment_text': text})
        
        if not resp:
            return False, f"Empty (HTTP {code})", code
        if resp.strip().startswith('<'):
            return False, "Session expired", code
        
        try:
            r = json.loads(resp)
        except:
            if '"status":"ok"' in resp:
                return True, "OK", 200
            return False, f"Parse err: {resp[:60]}", code
        
        if r.get('status') == 'ok':
            return True, "OK", 200
        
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
    if not sc:
        return None, None
    
    alpha = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'
    mid = 0
    for ch in sc:
        mid = mid * 64 + alpha.index(ch)
    return str(mid), sc


# ==========================================
#  BOT ENGINE - FASTER WITH UA ROTATION
# ==========================================
class Bot:
    def __init__(self):
        self.api = InstaAPI()
        self.running = False
        self.thread = None
        self.media_id = None
        self.shortcode = None
        self.session_id_mode = False
        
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
        self.ua_rotations = 0
    
    def do_login(self):
        self.status = "🔐 LOGGING IN..."
        print(f"[🔐] Login: @{USERNAME}")
        print(f"[🔄] UA Pool: {len(ua_mgr.agents)} agents loaded")
        
        ok, msg = self.api.login(USERNAME, PASSWORD)
        
        if ok:
            self.status = "✅ LOGGED IN"
            self.last_e = "-"
            print(f"[✅] {msg}")
            
            mid, sc = url_to_media_id(REEL_URL)
            if mid:
                self.media_id = mid
                self.shortcode = sc
                print(f"[🎬] Reel: {sc} → {mid}")
                return True
            else:
                self.status = "❌ INVALID REEL URL"
                self.last_e = "Reel URL galat hai"
                return False
        else:
            self.status = "❌ LOGIN FAILED"
            self.last_e = msg
            print(f"[❌] {msg}")
            
            if 'checkpoint' in msg.lower() or '2fa' in msg.lower():
                self.status = "⚠️ NEED SESSION ID"
                self.last_e = "Password login blocked. Session ID use karo"
            
            return False
    
    def do_session_login(self, sid):
        self.status = "🔐 SESSION LOGIN..."
        self.api = InstaAPI()
        
        ok, msg = self.api.login_session_id(sid)
        if ok:
            self.status = "✅ LOGGED IN (Session)"
            self.last_e = "-"
            self.session_id_mode = True
            
            mid, sc = url_to_media_id(REEL_URL)
            if mid:
                self.media_id = mid
                self.shortcode = sc
                return True
        
        self.status = "❌ SESSION FAILED"
        self.last_e = msg
        return False
    
    def worker(self):
        """FASTER worker with UA rotation on every comment"""
        
        consecutive_ok = 0
        consecutive_fail = 0
        
        while self.running:
            try:
                self.burst += 1
                # BIGGER bursts since UA rotation reduces fingerprinting
                bc = random.randint(8, 18)
                self.status = f"🟢 RUNNING (Burst #{self.burst} | {bc} comments)"
                
                for i in range(bc):
                    if not self.running:
                        break
                    
                    txt = TextGen.make()
                    self.last_c = txt
                    
                    # Track which UA is being used
                    self.last_ua = self.api.current_ua[:50] + "..."
                    self.ua_rotations = ua_mgr.total_rotations
                    
                    try:
                        ok, msg, code = self.api.comment(self.media_id, txt)
                        self.t += 1
                        
                        if ok:
                            self.s += 1
                            self.last_e = "-"
                            self.times.append(time.time())
                            consecutive_ok += 1
                            consecutive_fail = 0
                            
                            ua_short = self.api.current_ua.split(')')[ 0] + ')'
                            print(f"[✅] #{self.s}: {txt}  |  UA: {ua_short[:40]}")
                        else:
                            self.f += 1
                            self.last_e = msg
                            consecutive_fail += 1
                            consecutive_ok = 0
                            print(f"[❌] {msg} | UA: {self.api.current_ua[:30]}...")
                            
                            ml = msg.lower()
                            
                            if code == 429 or 'rate' in ml or 'limit' in ml or 'wait' in ml:
                                # SHORTER wait because UA rotation helps
                                w = random.uniform(30, 70)
                                self.status = f"⏸️ RATE LIMIT ({w:.0f}s)"
                                print(f"[⏸️] Rate limit! {w:.0f}s (UA will rotate)")
                                time.sleep(w)
                                break
                            
                            elif 'block' in ml or 'spam' in ml or 'feedback' in ml:
                                w = random.uniform(120, 300)
                                self.status = f"🚫 BLOCKED ({w:.0f}s)"
                                print(f"[🚫] Blocked! {w:.0f}s rest")
                                time.sleep(w)
                                break
                            
                            elif 'login' in ml or 'session' in ml or code == 401:
                                self.status = "🔒 SESSION EXPIRED"
                                print("[🔒] Re-login...")
                                self.do_login()
                                break
                            
                            elif consecutive_fail >= 5:
                                w = random.uniform(60, 120)
                                self.status = f"⚠️ 5 FAILS ({w:.0f}s)"
                                print(f"[⚠️] 5 consecutive fails, cooling {w:.0f}s")
                                time.sleep(w)
                                consecutive_fail = 0
                                break
                            else:
                                time.sleep(2)
                                continue
                    
                    except Exception as e:
                        self.f += 1
                        self.t += 1
                        self.last_e = str(e)[:60]
                        time.sleep(3)
                    
                    # Speed calc
                    now = time.time()
                    self.times = [x for x in self.times if now - x < 60]
                    self.speed = f"{len(self.times)}/min"
                    
                    # FASTER delays (UA rotation = less fingerprint risk)
                    # Adaptive: fast when succeeding, slow when failing
                    if consecutive_ok > 5:
                        # Going well - speed up
                        d = random.uniform(1.0, 2.5)
                    elif consecutive_ok > 2:
                        d = random.uniform(1.5, 3.5)
                    else:
                        d = random.uniform(2.0, 4.0)
                    
                    # Occasional longer pause (human-like)
                    if random.random() < 0.05:
                        d += random.uniform(2, 5)
                    
                    time.sleep(d)
                
                # SHORTER burst rest (UA rotation = safer)
                if self.running:
                    if consecutive_ok > 10:
                        rest = random.uniform(5, 15)
                    else:
                        rest = random.uniform(10, 25)
                    
                    self.status = f"😴 REST ({rest:.0f}s) | UA Pool: {len(ua_mgr.agents)}"
                    print(f"[😴] Rest {rest:.0f}s | Rotated {ua_mgr.total_rotations} UAs so far")
                    time.sleep(rest)
                    
            except Exception as e:
                self.last_e = str(e)[:60]
                time.sleep(5)
        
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
        print(f"[🚀] Bot STARTED | UA Pool: {len(ua_mgr.agents)} | Rotation: ON")
        return True
    
    def stop(self):
        self.running = False

bot = Bot()


# ==========================================
#  WEB DASHBOARD (Updated with UA Stats)
# ==========================================
PAGE = """<!DOCTYPE html>
<html>
<head>
<title>Comment Bot + UA Rotation</title>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="refresh" content="4">
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Segoe UI',sans-serif;background:linear-gradient(135deg,#0f0c29,#302b63,#24243e);color:#fff;min-height:100vh;padding:15px}
.box{max-width:750px;margin:15px auto;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.12);border-radius:18px;padding:22px;backdrop-filter:blur(10px)}
h1{text-align:center;font-size:1.6em;margin-bottom:4px}
.sub{text-align:center;opacity:.5;margin-bottom:20px;font-size:.85em}
.sr{display:flex;justify-content:space-between;align-items:center;background:rgba(0,0,0,.3);padding:10px 16px;border-radius:10px;margin-bottom:16px}
.bd{padding:5px 14px;border-radius:18px;font-weight:bold;font-size:.82em}
.bg1{background:#00b894}.bg2{background:#d63031}.bg3{background:#fdcb6e;color:#2d3436}.bg4{background:#0984e3}.bg5{background:#6c5ce7}
.g{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:16px}
.c{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.08);padding:14px;border-radius:12px;text-align:center}
.c .n{font-size:1.8em;font-weight:bold;color:#ffd700}
.c .l{font-size:.72em;opacity:.7;margin-top:3px}
.btns{display:flex;gap:10px;justify-content:center;margin:20px 0;flex-wrap:wrap}
.btn{padding:12px 28px;border:none;border-radius:22px;font-size:.95em;font-weight:bold;cursor:pointer;color:#fff;text-decoration:none}
.btn:hover{opacity:.85;transform:scale(1.02)}
.b1{background:linear-gradient(135deg,#00b894,#00cec9)}
.b2{background:linear-gradient(135deg,#d63031,#e17055)}
.b3{background:linear-gradient(135deg,#0984e3,#6c5ce7)}
.b4{background:linear-gradient(135deg,#fdcb6e,#e17055)}
.info{background:rgba(0,0,0,.25);padding:14px;border-radius:10px;font-family:monospace;font-size:.8em;line-height:1.9}
.info .k{opacity:.6;display:inline-block;min-width:135px}
.info .v{color:#ffd700;word-break:break-all}.err{color:#ff7675}
.ua-box{background:rgba(0,200,100,.08);border:1px solid rgba(0,200,100,.2);padding:14px;border-radius:10px;margin:16px 0}
.ua-box h3{color:#00b894;margin-bottom:8px;font-size:.95em}
.ua-bar{background:rgba(0,0,0,.3);padding:6px 10px;border-radius:6px;font-family:monospace;font-size:.72em;color:#ffd700;margin:5px 0;word-break:break-all}
.sid-box{background:rgba(0,0,0,.3);padding:14px;border-radius:10px;margin:16px 0}
.sid-box input{width:100%;padding:10px;border-radius:8px;border:1px solid rgba(255,255,255,.2);background:rgba(255,255,255,.1);color:#fff;font-size:.9em;margin:8px 0}
.sid-box .guide{font-size:.75em;opacity:.6;line-height:1.6}
.foot{text-align:center;margin-top:15px;opacity:.35;font-size:.72em}
@media(max-width:600px){.g{grid-template-columns:repeat(2,1fr)}.btns{flex-direction:column;align-items:center}}
</style>
</head>
<body>
<div class="box">
<h1>🔥 Instagram Comment Bot</h1>
<div class="sub">UA Rotation Engine | Fast Mode | Anti-Block System</div>

<div class="sr">
<span>Status:</span>
<span class="bd {% if 'RUNNING' in st or '🟢' in st %}bg1{% elif 'STOP' in st or '⏹' in st %}bg2{% elif 'REST' in st or '😴' in st or '⏸' in st %}bg3{% elif '🔐' in st or 'LOGIN' in st %}bg4{% else %}bg5{% endif %}">{{st}}</span>
</div>

<div class="g">
<div class="c"><div class="n">{{s}}</div><div class="l">✅ Success</div></div>
<div class="c"><div class="n">{{f}}</div><div class="l">❌ Failed</div></div>
<div class="c"><div class="n">{{t}}</div><div class="l">📝 Total</div></div>
<div class="c"><div class="n">{{spd}}</div><div class="l">⚡ Speed</div></div>
<div class="c"><div class="n">{{burst}}</div><div class="l">🔄 Bursts</div></div>
<div class="c"><div class="n">{{ua_pool}}</div><div class="l">🎭 UA Pool</div></div>
<div class="c"><div class="n">{{ua_rotated}}</div><div class="l">🔀 Rotated</div></div>
<div class="c"><div class="n">{{started}}</div><div class="l">⏱️ Since</div></div>
</div>

<div class="ua-box">
<h3>🎭 User-Agent Rotation Engine</h3>
<div>Pool: <b>{{ua_pool}}</b> agents | Rotations: <b>{{ua_rotated}}</b> | Mode: <b>Least-Used First</b></div>
<div class="ua-bar">Current UA → {{last_ua}}</div>
<div style="display:flex;gap:8px;margin-top:8px;flex-wrap:wrap">
<a href="/reload_ua" class="btn b4" style="padding:8px 16px;font-size:.8em">🔄 Reload user.txt</a>
<span style="opacity:.5;font-size:.75em;align-self:center">Hot-reload without restart</span>
</div>
</div>

<div class="btns">
<a href="/login" class="btn b3">🔐 LOGIN</a>
<a href="/start" class="btn b1">▶️ START FAST</a>
<a href="/stop" class="btn b2">⏹️ STOP</a>
</div>

<div class="sid-box">
<b>🔑 Session ID Login (Agar Password Login Fail Ho):</b>
<form action="/session_login" method="POST">
<input name="sid" placeholder="Browser se Session ID paste karo..." required>
<button type="submit" class="btn b3" style="width:100%;margin-top:5px">🔐 Session ID se Login</button>
</form>
<div class="guide">
📱 <b>Session ID kaise nikale:</b><br>
1. Chrome me instagram.com kholo (logged in)<br>
2. F12 key dabao → Application tab<br>
3. Cookies → instagram.com → "sessionid" ki VALUE copy karo
</div>
</div>

<div class="info">
<div><span class="k">👤 Account:</span><span class="v">@{{user}}</span></div>
<div><span class="k">🎬 Reel:</span><span class="v">{{reel}}</span></div>
<div><span class="k">💬 Last Comment:</span><span class="v">{{lc}}</span></div>
<div><span class="k">🎭 Last UA:</span><span class="v">{{last_ua}}</span></div>
<div><span class="k">⚠️ Error:</span><span class="v err">{{le}}</span></div>
</div>

<div class="foot">🎭 UA Rotation ON | 🛡️ Anti-Block ON | 🔄 Text Variation ON | Auto-refresh 4s</div>
</div>
</body>
</html>"""

@app.route('/')
def home():
    return render_template_string(PAGE,
        st=bot.status, s=bot.s, f=bot.f, t=bot.t,
        spd=bot.speed, burst=bot.burst, started=bot.started,
        user=USERNAME, lc=bot.last_c, le=bot.last_e,
        reel=bot.shortcode or REEL_URL[-20:],
        ua_pool=len(ua_mgr.agents),
        ua_rotated=ua_mgr.total_rotations,
        last_ua=bot.last_ua)

@app.route('/login')
def login():
    threading.Thread(target=bot.do_login, daemon=True).start()
    time.sleep(1)
    return redirect('/')

@app.route('/session_login', methods=['POST'])
def session_login():
    from flask import request
    sid = request.form.get('sid', '').strip()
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
    """Hot-reload user.txt without restarting bot"""
    ua_mgr.reload()
    return redirect('/')

@app.route('/api/stats')
def api_stats():
    return jsonify(
        status=bot.status,
        success=bot.s,
        failed=bot.f,
        total=bot.t,
        speed=bot.speed,
        burst=bot.burst,
        last_comment=bot.last_c,
        last_error=bot.last_e,
        ua_pool=len(ua_mgr.agents),
        ua_rotations=ua_mgr.total_rotations,
        current_ua=bot.last_ua
    )

@app.route('/api/ua')
def api_ua():
    """See all loaded user-agents"""
    return jsonify(
        total=len(ua_mgr.agents),
        rotations=ua_mgr.total_rotations,
        agents=ua_mgr.agents[:50],
        usage=dict(list(ua_mgr.use_count.items())[:20])
    )

if __name__ == '__main__':
    print("=" * 55)
    print("  🔥 INSTAGRAM COMMENT BOT")
    print("  🎭 USER-AGENT ROTATION ENGINE")
    print(f"  📂 UA File: {UA_FILE}")
    print(f"  🎭 UAs Loaded: {len(ua_mgr.agents)}")
    print("=" * 55)
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)