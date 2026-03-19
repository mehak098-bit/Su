# ============================================
#  INSTAGRAM GIF COMMENT BOT - TURBO
#  Login → Session → Random GIF Bhejta Rahe
#  GIPHY API + Pre-stored GIFs + Fast Fast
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
import uuid
from datetime import datetime

app = Flask(__name__)

# ==========================================
#  CONFIG
# ==========================================
USERNAME  = "hey_abhi_9292"
PASSWORD  = "8082119076"
REEL_URL  = "https://www.instagram.com/reel/DV5XgV0jkrD/"
UA_FILE   = "user.txt"

# ==========================================
#  SPEED MODES
# ==========================================
MODES = {
    'TURBO': {
        'name': '🚀 TURBO (No Rest)',
        'burst_min': 40, 'burst_max': 80,
        'delay_min': 0.3, 'delay_max': 0.8,
        'rest_min': 0, 'rest_max': 0,
        'rate_wait': (8, 20), 'block_wait': (25, 50),
    },
    'FAST': {
        'name': '⚡ FAST',
        'burst_min': 20, 'burst_max': 40,
        'delay_min': 0.5, 'delay_max': 1.2,
        'rest_min': 1, 'rest_max': 3,
        'rate_wait': (12, 30), 'block_wait': (40, 80),
    },
    'SAFE': {
        'name': '🛡️ SAFE',
        'burst_min': 5, 'burst_max': 12,
        'delay_min': 2.0, 'delay_max': 4.0,
        'rest_min': 8, 'rest_max': 20,
        'rate_wait': (50, 100), 'block_wait': (180, 360),
    },
}

# ==========================================
#  USER-AGENT MANAGER
# ==========================================
class UAManager:
    FALLBACK = [
        'Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 Chrome/120.0.6099.43 Mobile Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/121.0.0.0 Safari/537.36',
        'Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 Safari/604.1',
    ]

    def __init__(self):
        self.agents = []
        self.idx = 0
        self.lock = threading.Lock()
        self.rotations = 0
        self.load()

    def load(self):
        loaded = []
        try:
            if os.path.exists(UA_FILE):
                with open(UA_FILE, 'r', encoding='utf-8') as f:
                    for line in f:
                        ua = line.strip().strip("'\"").rstrip(',').strip()
                        if ua and len(ua) > 20 and not ua.startswith('#'):
                            loaded.append(ua)
                if loaded:
                    print(f"[📂] {len(loaded)} User-Agents loaded")
        except Exception as e:
            print(f"[⚠️] UA load error: {e}")

        self.agents = loaded if loaded else self.FALLBACK[:]
        random.shuffle(self.agents)

    def get(self):
        with self.lock:
            ua = self.agents[self.idx % len(self.agents)]
            self.idx += 1
            self.rotations += 1
            if self.idx >= len(self.agents):
                self.idx = 0
                random.shuffle(self.agents)
            return ua

    def reload(self):
        self.load()

ua_mgr = UAManager()


# ==========================================
#  GIF BANK — GIPHY IDs Manager
#  Pre-stored + GIPHY API Fetch + IG Search
# ==========================================
class GIFBank:
    """
    100+ pre-stored GIF IDs + Runtime fetch
    Har comment me alag GIF jayega
    """

    # GIPHY API keys (public/beta - multiple fallbacks)
    GIPHY_KEYS = [
        'Gc7131jiJuvI7IdN0HZ1D7nh0ow5BU6g',
        'GlVGYHkr3WSBnllca54iNt0yFbjz7L65',
        '3eFQvabDx69SMoOemSPiYfh9FY0nzO9x',
        'dc6zaTOxFJmzC',
    ]

    # Search queries — diverse GIF results
    QUERIES = [
        'happy', 'winner', 'celebration', 'fire', 'cool',
        'thumbs up', 'clapping', 'dance', 'party', 'wow',
        'congratulations', 'excited', 'yes', 'awesome', 'love',
        'funny', 'reaction', 'amazing', 'best', 'victory',
        'champion', 'king', 'legend', 'boom', 'lit',
        'heart', 'laugh', 'smile', 'crazy', 'mind blown',
    ]

    # Pre-stored GIPHY IDs (100+ real popular GIFs)
    PRESET = [
        # Celebrations
        'artj1R3gAdCWk', 'g9582DNuQppxC', 'kyLYXonQYYfwYDIeZl',
        'l0MYt5jPR6QX5pnqM', '3o7TKSjRrfIPjeiVyM', 'pa37AAGzKXoek',
        '2RGhmKXcl0ViM', 'nXxOjZrbnbRxS', 'xUA7bdM9N8ipPOrgxW',
        'fdyZ3qI0GVZC0', '3ohzdIuqJoo8QdKlnW', 'BPJmOQ76Rh2wQ',
        # Thumbs up / OK
        '5GoVLqeAOo6PK', 'l3V0doGbp2EDaLHJC', 'XreQmk7ETCak0',
        '111ebonMs90YLu', 'YRuFixSNWFVcXaxpmA', 'WnIu6UROT5mBddvBn',
        # Fire / Cool
        'xT9IgDEI1iZyb2wqo8', '26BRBKqUiq586bRVm', 'l4FGGafcODkBIXxaU',
        '3oEjI6SIIHBdRxXI40', 'l0HlBO7eyXzSZkJri', 'fnK0jeA8vIh2QL7GHn',
        # Dance / Party
        '3o7abKhOpu0NwenH3O', 'l0HlvCa6EW3mtI3bW', 'ckeHl52mNtoq2naEfO',
        'DhstvI3zZ598Nb1rFf', '5xaOcLDE64IbqTvTRi', 'l3q2XhfQ8oCkm1Ts4',
        # Clapping / Applause
        '26u4cqiYI30juCOGY', '26gsjCZpPolPr596U', 'NEvPzZ8bd1V4Y',
        '3o6Zt6KHxJTbXCnSvu', 'osjgQPWRx3cac', 'l2JhIUyUs8KDCCf3W',
        # Happy / Excited
        'xT0xeJpnrWC3XWblEk', '5VKbvrjxpVJCM', '6nuiJjOOQBBn2',
        'xTiTnEHBh7qUO3gOEg', 'yoJC2GnSClbgQyVIkU', 'l1J9EdzfOSgfyueLm',
        # Love / Heart
        '26BRv0ThflsHCqDrG', '3oEjHV0z8S7WM4MwnK', '26FLgGTPUDH6UGAbm',
        'M90mJvfWfd5mbUuULX', 'l4FGpP4lxGGgK5CBW', '3o7TKoWXm3okO1kgHm',
        # Funny / LOL
        '10JhviFuU2gWD6', 'ZqlvCTNHpqrio', 'Q7ozWVYCR0nyW2rvPW',
        'xT9IgkgwQDqp0utHFK', '3oEjHAUOqG3lSS0f1C', 'OYgevlHFf9oI',
        # Mind Blown / WOW
        'xT0xeJpnrWC3XWblEk', '26ufdipQqU2lhNA4g', 'l0IylOPCNkiqOgMyA',
        '3kzJvEciJa94SMW3hN', 'Um3ljJl8jrnHy', '26AHG5KGFxOb6vlDO',
        # Reactions
        'l41YoRJRdmBFJIKaC8', '3o7btPCcdNniyf0ArS', 'LSNqpYqGRqwrS',
        '26FLgGTPUDH6UGAbm', 'l0ExbhiRMjJkJxWww', '12NUbkX6p4xOO4',
        # Victory / Winner
        '3o7abGQa0aRJUurpIA', 'xT8qBvOmIEZyE2XyJG', '3oEjI4sFlp73fvEYgw',
        'jJQC2puVZpTMO4vUs0', 'lMameLIF8voLu8HxWV', 'WmWGvjIoXG9NeSmLUw',
        # More random popular
        '13CoXDiaCcCoyk', 'VgY4dDdN45laIFbgFr', 'JIX9t2j0ZTN9S',
        'l1J9EdzfOSgfyueLm', 'xTiTnEHBh7qUO3gOEg', 'l46CyJmS9KUPOkzsY',
        'YnkMcHgNIMW4Yfre89', 'U4DswrBiaz0p67ZweH', 'S9oNGC1E42VT2nuuE',
        '26xBI73gWquCBBCDe', 'y3J2BOqY0fEhkG6Mhg', 'h2OLfcSKKthRK',
        # Extra batch
        'KEYbcgR8oKQQwjABkj', '3oFzlZMqJnMNqWeczC', 'l3V0wkQ2FMBWyuSsk',
        'xUPGcdeU3wgEeFDz5C', 'ely3apij36BJhoZ234', 'GStLeae4F7VIs',
        'KzDqC8LvVC4lW', '2A75RyXVz2NCW4fPi1', 'PkX6O4vfRfzqb7MWFJ',
        '26tPplGWjN0xLyJ3i', 'RLWwOuPbqObupogOLH', 'cXblnKXr2BQOaYnTni',
    ]

    def __init__(self):
        self.gifs = list(set(self.PRESET))  # Remove duplicates
        self.fetched_count = 0
        self.lock = threading.Lock()
        self.used = {}  # Track usage
        self.total_sent = 0
        self.last_gif_id = ""
        print(f"[🎬] GIF Bank: {len(self.gifs)} pre-stored GIFs")

    def fetch_from_giphy(self):
        """Fetch fresh GIFs from GIPHY API"""
        fetched = []
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE

        for key in self.GIPHY_KEYS:
            if len(fetched) > 200:
                break

            for query in random.sample(self.QUERIES, min(10, len(self.QUERIES))):
                try:
                    url = (f'https://api.giphy.com/v1/gifs/search'
                           f'?api_key={key}&q={urllib.parse.quote(query)}'
                           f'&limit=50&rating=g')

                    req = urllib.request.Request(url, headers={
                        'User-Agent': ua_mgr.get(),
                        'Accept': 'application/json',
                    })

                    handler = urllib.request.HTTPSHandler(context=ctx)
                    opener = urllib.request.build_opener(handler)
                    resp = opener.open(req, timeout=10)
                    data = json.loads(resp.read().decode('utf-8'))

                    if data.get('data'):
                        for g in data['data']:
                            gid = g.get('id', '')
                            if gid and gid not in fetched:
                                fetched.append(gid)

                    time.sleep(0.3)

                except Exception as e:
                    continue

            if fetched:
                break  # Found working key

        if fetched:
            with self.lock:
                before = len(self.gifs)
                self.gifs = list(set(self.gifs + fetched))
                self.fetched_count = len(fetched)
                print(f"[✅] GIPHY API: +{len(fetched)} GIFs (Total: {len(self.gifs)})")
        else:
            print(f"[⚠️] GIPHY API failed, using {len(self.gifs)} pre-stored")

        return len(fetched)

    def fetch_from_instagram(self, api_obj):
        """Fetch GIFs from Instagram's GIPHY search (needs session)"""
        fetched = []
        queries = random.sample(self.QUERIES, min(8, len(self.QUERIES)))

        for query in queries:
            try:
                url = (f'https://i.instagram.com/api/v1/creatives/'
                       f'story_media_search_keyed_format/'
                       f'?request_surface=comments_v2'
                       f'&q={urllib.parse.quote(query)}')

                resp = api_obj._get(url, {
                    'X-IG-App-ID': '936619743392459',
                    'X-CSRFToken': api_obj.csrf,
                })

                if resp:
                    data = json.loads(resp)
                    # Try different response formats
                    results = (data.get('results', []) or
                              data.get('data', []) or
                              data.get('giphy', {}).get('results', []))

                    for item in results:
                        gid = ''
                        if isinstance(item, dict):
                            gid = (item.get('id', '') or
                                  item.get('giphy_id', '') or
                                  item.get('media', {}).get('id', ''))
                        if gid:
                            fetched.append(gid)

                time.sleep(0.5)
            except:
                continue

        if fetched:
            with self.lock:
                self.gifs = list(set(self.gifs + fetched))
                print(f"[✅] IG Search: +{len(fetched)} GIFs")

        return len(fetched)

    def get_random(self):
        """Get a RANDOM GIF ID (never same twice in a row)"""
        with self.lock:
            if not self.gifs:
                return self.PRESET[0]

            gif = random.choice(self.gifs)
            # Avoid same GIF twice
            attempts = 0
            while gif == self.last_gif_id and attempts < 5:
                gif = random.choice(self.gifs)
                attempts += 1

            self.last_gif_id = gif
            self.total_sent += 1
            self.used[gif] = self.used.get(gif, 0) + 1
            return gif

    def get_least_used(self):
        """Get the LEAST used GIF"""
        with self.lock:
            if not self.gifs:
                return self.PRESET[0]
            gif = min(self.gifs, key=lambda x: self.used.get(x, 0))
            self.last_gif_id = gif
            self.total_sent += 1
            self.used[gif] = self.used.get(gif, 0) + 1
            return gif

    def stats(self):
        return {
            'total_gifs': len(self.gifs),
            'total_sent': self.total_sent,
            'fetched_from_api': self.fetched_count,
            'unique_used': len(self.used),
        }

gif_bank = GIFBank()


# ==========================================
#  TEXT GENERATOR (Backup mode)
# ==========================================
class TextGen:
    EMOJIS = ['🔥','💯','⚡','✨','🏆','👑','💪','🚀','🎯','🥇',
              '😎','🤩','🙌','👏','🎉','💥','⭐','🌟','💫','🤘']
    TEXTS = [
        "I am winner", "I'm winner", "i am winner",
        "I AM WINNER", "Winner here", "Im winner",
        "I am the winner", "I am a winner",
    ]
    INV = ['\u200b','\u200c','\u200d','\u2060']

    @staticmethod
    def make():
        text = random.choice(TextGen.TEXTS)
        e1 = random.choice(TextGen.EMOJIS)
        e2 = random.choice(TextGen.EMOJIS)
        inv = random.choice(TextGen.INV)
        m = random.randint(1, 8)
        if m == 1:   return f"{e1} {text} {e2}"
        elif m == 2: return f"{text} {e1}"
        elif m == 3: return f"{e1}{e2} {text}"
        elif m == 4: return f"{text}{inv}{e1}"
        elif m == 5: return f"{inv}{text} {e1}{e2}"
        elif m == 6: return f"{text}{'!' * random.randint(1,3)} {e1}"
        elif m == 7: return f"{random.choice(['Yes','Bro',''])} {text} {e1}".strip()
        else:        return f"{e1}{inv}{text}{inv}{e2}"


# ==========================================
#  INSTAGRAM API — SESSION BASED
#  Login → Session Create → GIF Comment
# ==========================================
class InstaAPI:
    # Mobile API User-Agents (for i.instagram.com)
    MOBILE_UAS = [
        'Instagram 275.0.0.27.98 Android (30/11; 420dpi; 1080x2400; samsung; SM-G991B; o1s; exynos2100; en_US; 458229258)',
        'Instagram 275.0.0.27.98 Android (33/13; 440dpi; 1080x2340; Google; Pixel 7; panther; tensor; en_US; 458229258)',
        'Instagram 275.0.0.27.98 Android (31/12; 420dpi; 1080x2400; samsung; SM-S908B; b0q; samsungexynos2200; en_US; 458229258)',
        'Instagram 275.0.0.27.98 Android (34/14; 440dpi; 1080x2400; samsung; SM-S918B; dm3q; qcom; en_US; 458229258)',
        'Instagram 275.0.0.27.98 Android (30/11; 440dpi; 1080x2340; Xiaomi; M2101K6G; alioth; qcom; en_US; 458229258)',
        'Instagram 275.0.0.27.98 Android (33/13; 420dpi; 1080x2400; OnePlus; CPH2449; OP594DL1; qcom; en_US; 458229258)',
    ]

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
        self.session_id = ''
        self.logged_in = False
        self.current_ua = ua_mgr.get()
        self.device_uuid = str(uuid.uuid4())
        self.android_id = f'android-{uuid.uuid4().hex[:16]}'

    def _rotate_ua(self):
        self.current_ua = ua_mgr.get()
        return self.current_ua

    def _dec(self, resp):
        data = resp.read()
        enc = resp.headers.get('Content-Encoding', '')
        if 'gzip' in enc:
            try: data = gzip.GzipFile(fileobj=io.BytesIO(data)).read()
            except: pass
        return data.decode('utf-8', errors='ignore')

    def _get(self, url, h=None):
        headers = {
            'User-Agent': self.current_ua,
            'Accept': 'text/html,application/xhtml+xml,*/*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate',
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

    def _post_mobile(self, url, data, h=None):
        """POST to i.instagram.com (Mobile API)"""
        mobile_ua = random.choice(self.MOBILE_UAS)
        headers = {
            'User-Agent': mobile_ua,
            'Accept': '*/*',
            'Accept-Language': 'en-US',
            'Accept-Encoding': 'gzip, deflate',
            'Content-Type': 'application/x-www-form-urlencoded',
            'X-CSRFToken': self.csrf,
            'X-IG-App-ID': '567067343352427',
            'X-IG-Device-ID': self.device_uuid,
            'X-IG-Android-ID': self.android_id,
            'X-IG-Connection-Type': 'WIFI',
            'X-IG-Capabilities': '3brTvx0=',
            'Host': 'i.instagram.com',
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
            if c.name == 'sessionid':
                self.session_id = c.value

    def login(self, user, pwd):
        """Login → Session Create"""
        print(f"[🔐] Creating session for @{user}...")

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
            return False, "CSRF nahi mila"

        ts = int(time.time())
        resp, code = self._post('https://www.instagram.com/accounts/login/ajax/', {
            'username': user,
            'enc_password': f'#PWD_INSTAGRAM_BROWSER:0:{ts}:{pwd}',
            'queryParams': '{}',
            'optIntoOneTap': 'false',
            'stopDeletionNonce': '',
            'trustedDeviceRecords': '{}',
        })

        if not resp: return False, f"Empty (HTTP {code})"
        if resp.strip().startswith('<'): return False, "HTML blocked"

        try: result = json.loads(resp)
        except: return False, f"Bad JSON: {resp[:80]}"

        self._sync_csrf()

        if result.get('authenticated'):
            self.logged_in = True
            self.uid = str(result.get('userId', ''))
            print(f"[✅] Session created! UID: {self.uid}")
            print(f"[🔑] Session ID: {self.session_id[:20]}...")
            return True, f"Session created! UID: {self.uid}"

        if result.get('two_factor_required'):
            return False, "2FA - Session ID use karo"
        if result.get('checkpoint_url'):
            return False, "Checkpoint - App me verify karo"

        return False, f"Failed: {result.get('message', str(result)[:80])}"

    def login_session_id(self, sid):
        """Direct session ID login"""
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
        self.session_id = sid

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
            print(f"[✅] Session login OK!")
            return True, "Session ID login successful!"

        return False, "Session ID invalid/expired"

    # ========================================
    #  GIF COMMENT — Core Method
    # ========================================
    def comment_gif(self, media_id, gif_id, text=''):
        """
        Post GIF comment on reel/post
        Tries: Web API → Mobile API → Text fallback
        """
        self._sync_csrf()

        # ── METHOD 1: Web API with giphy_media_id ──
        url_web = f'https://www.instagram.com/api/v1/web/comments/{media_id}/add/'
        data_web = {
            'comment_text': text,
            'giphy_media_id': gif_id,
        }
        resp, code = self._post(url_web, data_web)

        if resp:
            try:
                r = json.loads(resp)
                if r.get('status') == 'ok':
                    return True, "GIF ✅ (Web)", 200, 'web'
            except:
                if '"status":"ok"' in resp:
                    return True, "GIF ✅ (Web)", 200, 'web'

        # ── METHOD 2: Mobile API (i.instagram.com) ──
        url_mobile = f'https://i.instagram.com/api/v1/media/{media_id}/comment/'
        data_mobile = {
            'comment_text': text,
            'delivery_class': 'giphy',
            'giphy_media_id': gif_id,
            '_csrftoken': self.csrf,
            '_uid': self.uid,
            '_uuid': self.device_uuid,
        }
        resp2, code2 = self._post_mobile(url_mobile, data_mobile)

        if resp2:
            try:
                r2 = json.loads(resp2)
                if r2.get('status') == 'ok':
                    return True, "GIF ✅ (Mobile)", 200, 'mobile'
            except:
                if '"status":"ok"' in resp2:
                    return True, "GIF ✅ (Mobile)", 200, 'mobile'

        # ── METHOD 3: Web API endpoint 2 ──
        url_web2 = f'https://www.instagram.com/web/comments/{media_id}/add/'
        data_web2 = {
            'comment_text': text,
            'giphy_media_id': gif_id,
        }
        resp3, code3 = self._post(url_web2, data_web2)

        if resp3:
            try:
                r3 = json.loads(resp3)
                if r3.get('status') == 'ok':
                    return True, "GIF ✅ (Web2)", 200, 'web2'
            except:
                if '"status":"ok"' in resp3:
                    return True, "GIF ✅ (Web2)", 200, 'web2'

        # Parse error
        err = ''
        for r, c in [(resp, code), (resp2, code2), (resp3, code3)]:
            if r:
                try:
                    err = json.loads(r).get('message', r[:60])
                except:
                    err = r[:60]
                if err: break

        return False, err or f"All methods failed (HTTP {code}/{code2})", code, 'none'

    # ── TEXT COMMENT (Backup) ──
    def comment_text(self, media_id, text):
        self._sync_csrf()
        url = f'https://www.instagram.com/api/v1/web/comments/{media_id}/add/'
        resp, code = self._post(url, {'comment_text': text})

        if not resp: return False, f"Empty (HTTP {code})", code
        if resp.strip().startswith('<'): return False, "Session expired", code

        try:
            r = json.loads(resp)
            if r.get('status') == 'ok': return True, "Text ✅", 200
            return False, r.get('message', str(r)[:60]), code
        except:
            if '"status":"ok"' in resp: return True, "Text ✅", 200
            return False, resp[:60], code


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
#  BOT ENGINE — GIF MODE + TEXT MODE
# ==========================================
class Bot:
    def __init__(self):
        self.api = InstaAPI()
        self.running = False
        self.thread = None
        self.media_id = None
        self.shortcode = None

        # Stats
        self.s = 0      # success
        self.f = 0      # failed
        self.t = 0      # total
        self.gif_s = 0   # gif success
        self.txt_s = 0   # text success (fallback)
        self.burst = 0
        self.status = "⏹️ STOPPED"
        self.last_c = "-"
        self.last_e = "-"
        self.last_ua = "-"
        self.last_gif = "-"
        self.last_method = "-"
        self.started = "-"
        self.speed = "0/min"
        self.times = []

        # Settings
        self.mode = 'TURBO'
        self.comment_mode = 'GIF'  # GIF / TEXT / BOTH
        self.gif_with_text = False  # Send text along with GIF?

    def set_mode(self, m):
        if m in MODES:
            self.mode = m
            return True
        return False

    def set_comment_mode(self, cm):
        if cm in ('GIF', 'TEXT', 'BOTH'):
            self.comment_mode = cm
            return True
        return False

    def do_login(self):
        self.status = "🔐 SESSION CREATE..."
        print(f"\n{'='*50}")
        print(f"[🔐] Login: @{USERNAME}")

        ok, msg = self.api.login(USERNAME, PASSWORD)

        if ok:
            self.status = "✅ SESSION CREATED"
            self.last_e = "-"

            mid, sc = url_to_media_id(REEL_URL)
            if mid:
                self.media_id = mid
                self.shortcode = sc
                print(f"[🎬] Target: {sc} → {mid}")

                # Fetch GIFs after login
                self.status = "📥 FETCHING GIFs..."
                threading.Thread(target=self._fetch_gifs, daemon=True).start()
                return True

            self.status = "❌ BAD URL"
            return False

        self.status = "❌ LOGIN FAILED"
        self.last_e = msg
        if 'checkpoint' in msg.lower() or '2fa' in msg.lower():
            self.status = "⚠️ SESSION ID CHAHIYE"
        return False

    def do_session_login(self, sid):
        self.status = "🔐 SESSION LOGIN..."
        self.api = InstaAPI()

        ok, msg = self.api.login_session_id(sid)
        if ok:
            self.status = "✅ SESSION ACTIVE"
            self.last_e = "-"
            mid, sc = url_to_media_id(REEL_URL)
            if mid:
                self.media_id = mid
                self.shortcode = sc
                threading.Thread(target=self._fetch_gifs, daemon=True).start()
                return True

        self.status = "❌ SESSION FAIL"
        self.last_e = msg
        return False

    def _fetch_gifs(self):
        """Background GIF fetching"""
        print("[📥] Fetching GIFs from GIPHY API...")
        gif_bank.fetch_from_giphy()

        print("[📥] Fetching GIFs from Instagram...")
        gif_bank.fetch_from_instagram(self.api)

        total = len(gif_bank.gifs)
        print(f"[✅] GIF Bank ready: {total} GIFs")
        self.status = f"✅ READY ({total} GIFs loaded)"

    def worker(self):
        """
        🎬 GIF COMMENT WORKER
        Login se session bana → Random GIF bhejta rahe → Fast fast
        """
        cfg = MODES[self.mode]
        con_ok = 0
        con_fail = 0
        t0 = time.time()

        print(f"\n{'='*50}")
        print(f"[🚀] GIF BOT STARTED!")
        print(f"[⚙️] Mode: {cfg['name']}")
        print(f"[🎬] GIF Pool: {len(gif_bank.gifs)}")
        print(f"[🎭] UA Pool: {len(ua_mgr.agents)}")
        print(f"[😴] REST: {'OFF' if cfg['rest_max']==0 else 'ON'}")
        print(f"{'='*50}\n")

        while self.running:
            try:
                self.burst += 1
                cfg = MODES[self.mode]
                bc = random.randint(cfg['burst_min'], cfg['burst_max'])
                self.status = f"🟢 {cfg['name']} | Burst #{self.burst} ({bc}x)"

                for i in range(bc):
                    if not self.running:
                        break

                    # ── Pick GIF + optional text ──
                    gif_id = gif_bank.get_random()
                    self.last_gif = gif_id

                    # Optional text with GIF
                    comment_text = ''
                    if self.gif_with_text or self.comment_mode == 'BOTH':
                        comment_text = TextGen.make()

                    self.last_ua = self.api.current_ua[:50] + "..."

                    try:
                        if self.comment_mode == 'TEXT':
                            # Pure text mode
                            txt = TextGen.make()
                            self.last_c = txt
                            ok, msg, code = self.api.comment_text(self.media_id, txt)
                            method = 'text'
                        else:
                            # GIF mode (GIF or BOTH)
                            self.last_c = f"🎬 GIF:{gif_id[:12]}... {comment_text}".strip()
                            ok, msg, code, method = self.api.comment_gif(
                                self.media_id, gif_id, comment_text
                            )

                        self.t += 1

                        if ok:
                            self.s += 1
                            self.last_e = "-"
                            self.last_method = method
                            self.times.append(time.time())
                            con_ok += 1
                            con_fail = 0

                            if method != 'text':
                                self.gif_s += 1
                            else:
                                self.txt_s += 1

                            print(f"[✅] #{self.s} | GIF:{gif_id[:15]} | via:{method} | UA#{ua_mgr.rotations}")

                        else:
                            self.f += 1
                            self.last_e = msg[:60] if msg else 'Unknown'
                            con_fail += 1
                            con_ok = 0

                            ml = (msg or '').lower()
                            print(f"[❌] {msg[:50]}")

                            # Rate limit
                            if code == 429 or any(w in ml for w in ['rate','limit','wait','slow']):
                                rw = cfg['rate_wait']
                                w = random.uniform(rw[0], rw[1])
                                self.status = f"⏸️ RATE LIMIT ({w:.0f}s)"
                                print(f"[⏸️] Rate limit {w:.0f}s")
                                time.sleep(w)
                                con_fail = 0
                                break

                            # Block
                            elif any(w in ml for w in ['block','spam','feedback','restrict']):
                                bw = cfg['block_wait']
                                w = random.uniform(bw[0], bw[1])
                                self.status = f"🚫 BLOCKED ({w:.0f}s)"
                                print(f"[🚫] Block {w:.0f}s")
                                time.sleep(w)
                                con_fail = 0
                                break

                            # Session expired
                            elif any(w in ml for w in ['login','session','auth']) or code == 401:
                                self.status = "🔒 RE-LOGIN..."
                                print("[🔒] Re-creating session...")
                                self.do_login()
                                break

                            # Too many fails
                            elif con_fail >= 10:
                                w = random.uniform(15, 30)
                                self.status = f"⚠️ {con_fail} FAILS ({w:.0f}s)"
                                print(f"[⚠️] {con_fail} fails, cooling {w:.0f}s")
                                time.sleep(w)
                                con_fail = 0
                                break

                            else:
                                time.sleep(0.5)

                    except Exception as e:
                        self.f += 1
                        self.t += 1
                        self.last_e = str(e)[:50]
                        time.sleep(1)

                    # Speed calc
                    now = time.time()
                    self.times = [x for x in self.times if now - x < 60]
                    self.speed = f"{len(self.times)}/min"

                    # Adaptive delay
                    if con_ok > 20:
                        d = random.uniform(cfg['delay_min'] * 0.5, cfg['delay_min'])
                    elif con_ok > 8:
                        d = random.uniform(cfg['delay_min'], cfg['delay_max'] * 0.7)
                    else:
                        d = random.uniform(cfg['delay_min'], cfg['delay_max'])

                    time.sleep(d)

                # Burst rest
                if self.running:
                    if cfg['rest_max'] == 0:
                        self.status = f"🚀 NO REST | Next burst..."
                        time.sleep(0.05)
                    else:
                        rest = random.uniform(cfg['rest_min'], cfg['rest_max'])
                        self.status = f"😴 Rest ({rest:.0f}s)"
                        time.sleep(rest)

            except Exception as e:
                self.last_e = str(e)[:50]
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
#  WEB DASHBOARD — GIF MODE
# ==========================================
PAGE = """<!DOCTYPE html>
<html>
<head>
<title>🎬 GIF Comment Bot</title>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="refresh" content="3">
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Segoe UI',sans-serif;background:linear-gradient(135deg,#0f0c29,#302b63,#24243e);color:#fff;min-height:100vh;padding:12px}
.bx{max-width:800px;margin:8px auto;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.1);border-radius:16px;padding:18px;backdrop-filter:blur(10px)}
h1{text-align:center;font-size:1.5em;margin-bottom:2px}
.sub{text-align:center;opacity:.5;margin-bottom:14px;font-size:.8em}
.sr{display:flex;justify-content:space-between;align-items:center;background:rgba(0,0,0,.3);padding:9px 14px;border-radius:10px;margin-bottom:12px;flex-wrap:wrap;gap:6px}
.bd{padding:4px 12px;border-radius:15px;font-weight:bold;font-size:.75em;white-space:nowrap}
.bg1{background:#00b894}.bg2{background:#d63031}.bg3{background:#fdcb6e;color:#2d3436}.bg4{background:#0984e3}.bg5{background:#6c5ce7}
.bgt{background:linear-gradient(135deg,#e74c3c,#f39c12);animation:pulse .8s infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.6}}
.g{display:grid;grid-template-columns:repeat(4,1fr);gap:7px;margin-bottom:12px}
.c{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.06);padding:10px 6px;border-radius:10px;text-align:center}
.c .n{font-size:1.5em;font-weight:bold;color:#ffd700}
.c .l{font-size:.65em;opacity:.6;margin-top:2px}
.modes{display:flex;gap:5px;justify-content:center;flex-wrap:wrap;margin:10px 0;padding:10px;background:rgba(0,0,0,.3);border-radius:10px}
.modes a{padding:7px 12px;border-radius:12px;font-size:.73em;font-weight:bold;text-decoration:none;color:#fff;border:2px solid transparent}
.modes a.active{border-color:#ffd700;box-shadow:0 0 10px rgba(255,215,0,.4)}
.m1{background:linear-gradient(135deg,#e74c3c,#c0392b)}
.m2{background:linear-gradient(135deg,#e67e22,#d35400)}
.m3{background:linear-gradient(135deg,#27ae60,#2ecc71)}
.cm{display:flex;gap:5px;justify-content:center;flex-wrap:wrap;margin:8px 0;padding:10px;background:rgba(0,0,0,.25);border-radius:10px}
.cm a{padding:7px 14px;border-radius:12px;font-size:.75em;font-weight:bold;text-decoration:none;color:#fff;border:2px solid transparent}
.cm a.active{border-color:#00b894;box-shadow:0 0 10px rgba(0,184,148,.4)}
.cm1{background:linear-gradient(135deg,#6c5ce7,#a29bfe)}
.cm2{background:linear-gradient(135deg,#00b894,#00cec9)}
.cm3{background:linear-gradient(135deg,#fd79a8,#e84393)}
.btns{display:flex;gap:8px;justify-content:center;margin:14px 0;flex-wrap:wrap}
.btn{padding:11px 24px;border:none;border-radius:20px;font-size:.88em;font-weight:bold;cursor:pointer;color:#fff;text-decoration:none}
.btn:hover{opacity:.85}
.b1{background:linear-gradient(135deg,#00b894,#00cec9)}
.b2{background:linear-gradient(135deg,#d63031,#e17055)}
.b3{background:linear-gradient(135deg,#0984e3,#6c5ce7)}
.gif-bx{background:rgba(108,92,231,.1);border:1px solid rgba(108,92,231,.2);padding:12px;border-radius:10px;margin:10px 0}
.gif-bx h3{color:#a29bfe;margin-bottom:6px;font-size:.88em}
.gif-bar{background:rgba(0,0,0,.3);padding:5px 8px;border-radius:5px;font-family:monospace;font-size:.68em;color:#ffd700;margin:4px 0;word-break:break-all}
.ua-bx{background:rgba(0,200,100,.06);border:1px solid rgba(0,200,100,.12);padding:10px;border-radius:10px;margin:8px 0}
.ua-bx h3{color:#00b894;font-size:.82em;margin-bottom:4px}
.info{background:rgba(0,0,0,.25);padding:12px;border-radius:10px;font-family:monospace;font-size:.72em;line-height:1.7}
.info .k{opacity:.6;display:inline-block;min-width:120px}
.info .v{color:#ffd700;word-break:break-all}.err{color:#ff7675}
.sid-bx{background:rgba(0,0,0,.3);padding:12px;border-radius:10px;margin:10px 0}
.sid-bx input{width:100%;padding:8px;border-radius:7px;border:1px solid rgba(255,255,255,.15);background:rgba(255,255,255,.08);color:#fff;font-size:.83em;margin:5px 0}
.sid-bx .gd{font-size:.68em;opacity:.5;line-height:1.4}
.foot{text-align:center;margin-top:10px;opacity:.3;font-size:.65em}
.spd-badge{background:linear-gradient(135deg,#f39c12,#e74c3c);padding:2px 8px;border-radius:8px;font-size:.68em;font-weight:bold}
@media(max-width:550px){.g{grid-template-columns:repeat(2,1fr)}.btns,.modes,.cm{flex-direction:column;align-items:center}}
</style>
</head>
<body>
<div class="bx">
<h1>🎬 Instagram GIF Bot</h1>
<div class="sub">Session Based | Random GIF | Fast Commenting | UA Rotation</div>

<div class="sr">
<span>Status:</span>
<span class="bd {% if 'TURBO' in st %}bgt{% elif '🟢' in st %}bg1{% elif 'STOP' in st %}bg2{% elif '⏸' in st or '😴' in st %}bg3{% elif '🔐' in st %}bg4{% else %}bg5{% endif %}">{{st}}</span>
{% if spd != '0/min' %}<span class="spd-badge">{{spd}}</span>{% endif %}
</div>

<div class="g">
<div class="c"><div class="n" style="color:#00b894">{{s}}</div><div class="l">✅ Success</div></div>
<div class="c"><div class="n" style="color:#d63031">{{f}}</div><div class="l">❌ Failed</div></div>
<div class="c"><div class="n" style="color:#a29bfe">{{gif_s}}</div><div class="l">🎬 GIFs Sent</div></div>
<div class="c"><div class="n" style="color:#e74c3c">{{spd}}</div><div class="l">⚡ Speed</div></div>
<div class="c"><div class="n">{{t}}</div><div class="l">📝 Total</div></div>
<div class="c"><div class="n">{{burst}}</div><div class="l">🔄 Burst</div></div>
<div class="c"><div class="n" style="color:#e67e22">{{gif_pool}}</div><div class="l">🎬 GIF Pool</div></div>
<div class="c"><div class="n">{{ua_pool}}</div><div class="l">🎭 UAs</div></div>
</div>

<!-- COMMENT MODE -->
<div class="cm">
<span style="opacity:.7;font-size:.75em;align-self:center;margin-right:4px">💬 MODE:</span>
<a href="/cmode/GIF" class="cm1 {% if cmode=='GIF' %}active{% endif %}">🎬 GIF Only</a>
<a href="/cmode/BOTH" class="cm3 {% if cmode=='BOTH' %}active{% endif %}">🎬+📝 GIF+Text</a>
<a href="/cmode/TEXT" class="cm2 {% if cmode=='TEXT' %}active{% endif %}">📝 Text Only</a>
</div>

<!-- SPEED MODE -->
<div class="modes">
<span style="opacity:.7;font-size:.73em;align-self:center;margin-right:4px">⚙️ SPEED:</span>
<a href="/mode/TURBO" class="m1 {% if mode=='TURBO' %}active{% endif %}">🚀 TURBO</a>
<a href="/mode/FAST" class="m2 {% if mode=='FAST' %}active{% endif %}">⚡ FAST</a>
<a href="/mode/SAFE" class="m3 {% if mode=='SAFE' %}active{% endif %}">🛡️ SAFE</a>
</div>

<div class="btns">
<a href="/login" class="btn b3">🔐 CREATE SESSION</a>
<a href="/start" class="btn b1">▶️ START GIF BOT</a>
<a href="/stop" class="btn b2">⏹️ STOP</a>
</div>

<div class="gif-bx">
<h3>🎬 GIF Engine — {{gif_pool}} GIFs Loaded</h3>
<div>Sent: <b>{{gif_sent}}</b> | API Fetched: <b>{{gif_fetched}}</b> | Method: <b>{{last_method}}</b></div>
<div class="gif-bar">Last GIF → {{last_gif}}</div>
<div style="display:flex;gap:6px;margin-top:6px;flex-wrap:wrap">
<a href="/fetch_gifs" class="btn b3" style="padding:6px 12px;font-size:.72em">📥 Fetch More GIFs</a>
<a href="/reload_ua" class="btn" style="padding:6px 12px;font-size:.72em;background:#6c5ce7">🔄 Reload UAs</a>
</div>
</div>

<div class="ua-bx">
<h3>🎭 UA Rotation — {{ua_pool}} agents | Rotations: {{ua_rot}}</h3>
<div class="gif-bar" style="max-height:30px;overflow:hidden">→ {{last_ua}}</div>
</div>

<div class="sid-bx">
<b>🔑 Session ID Login (Backup):</b>
<form action="/session_login" method="POST">
<input name="sid" placeholder="Session ID paste karo..." required>
<button type="submit" class="btn b3" style="width:100%;margin-top:4px;padding:9px;font-size:.82em">🔐 Session Login</button>
</form>
<div class="gd">Chrome → F12 → Application → Cookies → instagram.com → sessionid copy</div>
</div>

<div class="info">
<div><span class="k">👤 Account:</span><span class="v">@{{user}}</span></div>
<div><span class="k">🔑 Session:</span><span class="v">{{session_status}}</span></div>
<div><span class="k">🎬 Reel:</span><span class="v">{{reel}}</span></div>
<div><span class="k">💬 Last Sent:</span><span class="v">{{lc}}</span></div>
<div><span class="k">📡 Via:</span><span class="v">{{last_method}}</span></div>
<div><span class="k">⏱️ Started:</span><span class="v">{{started}}</span></div>
<div><span class="k">⚠️ Error:</span><span class="v err">{{le}}</span></div>
</div>

<div class="foot">🎬 GIF Bot | 🔑 Session Based | 🎭 {{ua_pool}} UAs | ⚡ {{spd}} | Auto-refresh 3s</div>
</div>
</body>
</html>"""


@app.route('/')
def home():
    gs = gif_bank.stats()
    session_ok = "✅ Active" if bot.api.session_id else "❌ No Session"
    if bot.api.session_id:
        session_ok += f" ({bot.api.session_id[:15]}...)"

    return render_template_string(PAGE,
        st=bot.status, s=bot.s, f=bot.f, t=bot.t,
        gif_s=bot.gif_s, spd=bot.speed, burst=bot.burst,
        started=bot.started, user=USERNAME,
        lc=bot.last_c, le=bot.last_e,
        reel=bot.shortcode or REEL_URL[-20:],
        gif_pool=gs['total_gifs'], gif_sent=gs['total_sent'],
        gif_fetched=gs['fetched_from_api'],
        last_gif=bot.last_gif, last_method=bot.last_method,
        ua_pool=len(ua_mgr.agents), ua_rot=ua_mgr.rotations,
        last_ua=bot.last_ua,
        mode=bot.mode, cmode=bot.comment_mode,
        session_status=session_ok,
    )


@app.route('/mode/<m>')
def set_mode(m):
    bot.set_mode(m.upper())
    return redirect('/')

@app.route('/cmode/<cm>')
def set_cmode(cm):
    bot.set_comment_mode(cm.upper())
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

@app.route('/fetch_gifs')
def fetch_gifs():
    def _fetch():
        gif_bank.fetch_from_giphy()
        if bot.api.logged_in:
            gif_bank.fetch_from_instagram(bot.api)
    threading.Thread(target=_fetch, daemon=True).start()
    return redirect('/')

@app.route('/reload_ua')
def reload_ua():
    ua_mgr.reload()
    return redirect('/')

@app.route('/api/stats')
def api_stats():
    gs = gif_bank.stats()
    return jsonify(
        status=bot.status, success=bot.s, failed=bot.f,
        total=bot.t, gifs_sent=bot.gif_s, speed=bot.speed,
        mode=bot.mode, comment_mode=bot.comment_mode,
        gif_pool=gs['total_gifs'], ua_pool=len(ua_mgr.agents),
        last_gif=bot.last_gif, last_error=bot.last_e,
        session_active=bool(bot.api.session_id),
    )


if __name__ == '__main__':
    print("=" * 55)
    print("  🎬 INSTAGRAM GIF COMMENT BOT")
    print(f"  🎬 GIF Pool: {len(gif_bank.gifs)} pre-stored")
    print(f"  🎭 UA Pool:  {len(ua_mgr.agents)} agents")
    print(f"  ⚙️  Mode:    {MODES[bot.mode]['name']}")
    print(f"  💬 Comment:  {bot.comment_mode}")
    print("=" * 55)
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)
