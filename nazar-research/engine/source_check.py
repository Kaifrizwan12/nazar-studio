"""source_check.py: does every cited link answer, and are the quoted words really on that page? Standard library only.
  python source_check.py <file.md or folder> ... [--sample 30] [--quoted]     --sample: about N links, the same each run; --quoted: only lines with a quote
  python source_check.py --selftest                                           no network
Reads http(s) links in .md/.txt files and the "quoted words" on the same line; skips code and base addresses ("X = https://...").
Links: ok = the page was read; DEAD = 404/410 or a title that says "not found"; unchecked = blocked, login, PDF, timeout, too large, private address.
Quotes: found; NOT FOUND = the pages on that line were read and none has the words; unchecked. "..." inside a quote skips words.
Unchecked is never a pass. Exit: 0 all passed, 1 something is dead or not found, 3 nothing failed but something is unchecked, or no link was found.
Cannot tell: whether the page is right or supports your sentence. Text a page loads by script is missed, so open a NOT FOUND by hand."""
import html, http.client, ipaddress, random, re, socket, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request, zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

UA, CAP, TIMEOUT, TOTAL, WORKERS, PAUSE = "Mozilla/5.0 (compatible; source-check/1.0)", 8_000_000, 20, 60, 4, 1.0
URL = re.compile(r"(?<!= )https?://[^\s<>\"'`|\\\]{}]+[<{]?")
QUOTE = re.compile(r'(?<!\w)"(?=\S)([^"]{3,400}?)(?<=\S)"(?!\w)|\u201c([^\u201c\u201d]{3,400})\u201d')
WALL = re.compile(r"(?i)checking your browser|just a moment|verify (that )?you are (a )?human|enable javascript|javascript is (disabled|required)|captcha|access denied")
COUNTS = ("ok", "DEAD", "unchecked", "quote found", "quote NOT FOUND", "quote unchecked")
FLAT = {0x2018: "'", 0x2019: "'", 0x201c: '"', 0x201d: '"', 0x2010: "-", 0x2011: "-", 0x2013: "-", 0x2014: "-", 0xad: None, 0x200b: None}

def guard(host, port):                 # refuse unless every address of the host is a public one
    for info in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM):
        ip = ipaddress.ip_address(info[4][0].split("%")[0]); ip = getattr(ip, "ipv4_mapped", None) or ip
        if not ip.is_global or ip.is_multicast: raise ValueError("private or local address")
def _conn(base):                       # runs for every hop of a redirect; the second look covers a name that changes its address
    def connect(self): guard(self.host, self.port); base.connect(self); guard(self.sock.getpeername()[0], self.port)
    return type("Guarded", (base,), {"connect": connect})
class _Web(urllib.request.HTTPSHandler, urllib.request.HTTPHandler):
    def http_open(self, req): return self.do_open(_conn(http.client.HTTPConnection), req)
    def https_open(self, req): return self.do_open(_conn(http.client.HTTPSConnection), req)

def fetch(url):                        # (status, content type, bytes); http and https only, no proxy, no cookies; only text is downloaded
    url = re.sub(r"^https?://github\.com/([^/]+/[^/]+)/blob/([^?]+).*", r"https://raw.githubusercontent.com/\1/\2", url)      # code: read the file itself
    op, end, data = urllib.request.OpenerDirector(), time.time() + TOTAL, b""
    for h in (_Web, urllib.request.HTTPRedirectHandler, urllib.request.HTTPDefaultErrorHandler, urllib.request.HTTPErrorProcessor): op.add_handler(h())
    req = urllib.request.Request(urllib.parse.quote(url, safe=":/?#[]@!$&'()*+,;=%~"), headers={"User-Agent": UA, "Accept": "text/html,text/plain,*/*;q=0.5"})
    with op.open(req, timeout=TIMEOUT) as r:
        kind = r.headers.get("Content-Type", "")
        while re.search(r"text|html|xml|json|^$", kind):
            part = r.read(65536); data += part
            if not part: break
            if len(data) > CAP or time.time() > end: raise ValueError("too large or too slow")
        return r.status, kind, zlib.decompressobj(31).decompress(data, CAP) if r.headers.get("Content-Encoding") == "gzip" else data

def norm(s):
    return re.sub(r"\s+(?=[.,;:!?)])", "", re.sub(r"\s+", " ", unicodedata.normalize("NFKC", html.unescape(s).translate(FLAT)))).strip().casefold()

def page(url, get):                    # (state, reason, readable text) of one link
    try: _, kind, data = get(url)
    except urllib.error.HTTPError as e: return ("DEAD" if e.code in (404, 410) else "unchecked"), "HTTP %d" % e.code, ""
    except Exception as e: return "unchecked", str(getattr(e, "reason", "") or e)[:60] or type(e).__name__, ""
    if data[:5] == b"%PDF-" or not re.search(r"text|html|xml|json|^$", kind): return "unchecked", "PDF or other file", ""
    enc = re.search(rb"charset=[\"']?([\w-]+)", kind.encode() + data[:2000])
    raw = data.decode("latin-1" if enc and re.match(rb"(?i)iso-8859|latin|windows-125", enc.group(1)) else "utf-8", "replace")
    if "html" not in kind and not re.search(r"(?i)<(html|body|head|!doctype)\b", raw[:3000]):
        return "ok", "", norm(re.sub(r"(?m)^\s*(//+|/?\*+|#+)", " ", raw))      # plain text or code: comment marks go
    if re.search(r"(?i)<title[^>]*>(\s*404\b|[^<]*\bnot found\b)", raw): return "DEAD", "says not found", ""
    text = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1\s*>|<!--.*?-->", " ", raw)
    text = norm(re.sub(r"<[^>]*>", "", re.sub(r"(?i)</?(p|div|li|ul|ol|h\d|br|tr|td|th|pre|section|dt|dd)\b[^>]*>", " ", text)))
    if len(text) < 200 or (len(text) < 2000 and WALL.search(raw)): return "unchecked", "blocked, or needs a browser", ""
    return "ok", "", text

def has(quote, text):                  # None if the quote is there, else a hint; "..." may skip words, the parts keep their order
    at = 0
    for part in re.split(r"\s*\[?(?:\.\.\.|\u2026)\]?\s*", quote):
        part = norm(part).rstrip(".,;:!?"); i, w = text.find(part, at), part.split()
        if i < 0:
            n = next((n for n in range(len(w), 1, -1) if " ".join(w[:n]) in text), 0); j = text.find(" ".join(w[:n]))
            return "page has: " + text[j:j + len(part) + 20] if n else "nothing close"
        at = i + len(part)

def cites(text):                       # [(line number, [links], [quotes])] for one file
    out, code = [], False
    for n, line in enumerate(text.split("\n"), 1):
        links, code = [], code ^ line.lstrip().startswith(("```", "~~~"))
        for u in (x.rstrip(".,;:!?*") for x in URL.findall(line) if x[-1] not in "<{"):      # "https://a/<name>" is a pattern, not a link
            while u.endswith(")") and u.count(")") > u.count("("): u = u[:-1].rstrip(".,;:!?*")
            links.append(u.split("#")[0])
        quotes = [] if code else [a or b for a, b in QUOTE.findall(re.sub(r"`[^`]*`", " ", URL.sub(" ", line)))]
        if links: out.append((n, list(dict.fromkeys(links)), list(dict.fromkeys(quotes))))
    return out
def check(rows, get=fetch, pause=PAUSE, show=print):      # rows = [(where, links, quotes)]; prints the report, returns the counts
    urls, hosts, got, c = dict.fromkeys(u for _, links, _ in rows for u in links), {}, {}, dict.fromkeys(COUNTS, 0)
    for u in urls: hosts.setdefault(u.split("/")[2].lower(), []).append(u)
    def site(group):
        for i, u in enumerate(group): time.sleep(pause if i else 0); got[u] = page(u, get)
    with ThreadPoolExecutor(WORKERS) as pool: list(pool.map(site, hosts.values()))
    for u in urls: c[got[u][0]] += 1; show("%-9s  %s  %s  %s" % (got[u][0], next(w for w, links, _ in rows if u in links), u, got[u][1]))
    for where, links, q in ((w, links, q) for w, links, quotes in rows for q in quotes):
        hints = [has(q, got[u][2]) for u in links if got[u][0] == "ok"]
        v = "found" if None in hints else "unchecked" if any(got[u][0] == "unchecked" for u in links) else "NOT FOUND"
        c["quote " + v] += 1
        if v == "NOT FOUND": show('NOT FOUND  %s  "%s"  %s' % (where, q, max(hints, key=len, default="link is dead")))
    show("%d links: " % len(urls) + ", ".join("%d %s" % (v, k) for k, v in c.items())); return c

def selftest():
    body = "<html><title>Guide</title><script>'never this text'</script><p>Objects should be <b>at least</b> 20&nbsp;cm wide, it\u2019s said.</p>" + "<p>filler</p>" * 40
    pages = {"pdf": b"%PDF-1.7", "bots": b"<html><title>Just a moment...</title>", "soft": b"<html><title>Page not found</title>" + b"x " * 400}
    def get(u):
        if u[-4:] in ("dead", "wall", "slow"): raise {"d": urllib.error.HTTPError(u, 404, "", {}, None), "l": urllib.error.HTTPError(u, 403, "", {}, None)}.get(u[-1], TimeoutError("timed out"))
        return (200, "text/html", pages.get(u.split("/")[-1], body.encode())) if "a.test" in u else fetch(u)      # the real guard: refuses before sending
    run = lambda s: {k: v for k, v in check([("t:%d" % n, a, b) for n, a, b in cites(s)], get, 0, lambda _: None).items() if v}
    assert run('S1 https://a.test/x . "should be at least 20 cm wide, it\'s"') == {"ok": 1, "quote found": 1} == run('(https://a.test/x) \u201cObjects ... 20 cm wide.\u201d')
    assert run('https://a.test/x "should be at least 30 cm wide"') == {"ok": 1, "quote NOT FOUND": 1} == run('https://a.test/x "never this text"')
    assert run('https://a.test/dead "at least"') == {"DEAD": 1, "quote NOT FOUND": 1} and run("https://a.test/soft") == {"DEAD": 1}
    for u in ("a.test/wall", "a.test/slow", "a.test/pdf", "a.test/bots", "127.0.0.1/x", "10.0.0.1/x", "169.254.169.254/x"):
        assert run('http://%s "at least"' % u) == {"unchecked": 1, "quote unchecked": 1}, u
    assert page("http://127.0.0.1/", fetch)[1] == "private or local address" and run('https://a.test/x https://a.test/pdf "no such words"')["quote unchecked"] == 1
    assert cites('[a](https://a.test/b_(c)), `say("hi")` 5" x 7" https://a.test/<tag>/x M = https://a.test/') == [(1, ["https://a.test/b_(c)"], [])]
    print("source_check SELFTEST PASS")
if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    a = sys.argv[1:] or ["-h"]
    if a[0] in ("-h", "--help", "--selftest"): selftest() if a[0] == "--selftest" else print(__doc__); sys.exit(0)
    want, seen, paths = int(a.pop(a.index("--sample") + 1)) if "--sample" in a else 0, set(), [Path(x) for x in a if not x.startswith("--")]
    if not paths or not all(p.exists() for p in paths): print("no such file or folder"); sys.exit(2)
    files = [f for p in paths for f in ([p] if p.is_file() else sorted(x for x in p.rglob("*") if x.suffix.lower() in (".md", ".txt")))]
    rows = [("%s:%d" % (f.name, n), links, q) for f in files for n, links, q in cites(f.read_text(encoding="utf-8", errors="replace")) if q or "--quoted" not in a]
    if want: random.Random(0).shuffle(rows); rows = [r for r in rows if len(seen) < want and (seen.update(r[1]) or True)]
    c = check(rows); sys.exit(1 if c["DEAD"] or c["quote NOT FOUND"] else 3 if c["unchecked"] or c["quote unchecked"] or not rows else 0)
