# EnhanceYT server, part "lyrics": loaded by enhanceyt_server.py into its one namespace, in order
# lyrics: what to search LRCLIB for. YouTube's titles carry extras ("[MV] IU(아이유) _ Blueming(블루밍)",
# "Palette (feat. G-DRAGON)") and channel names ("이지금 [IU Official]", "IU - Topic"); the lyrics are
# under the plain title and artist. The same rules as the apps' (engine/Lyrics.kt).
def _ly_clean(s):
    return re.sub(r"\s+", " ", re.sub(r"[\"'“”‘’|]", " ", s)).strip()


def _song_parts(title, channel):
    """([titles], [artists]) a video's title and channel name stand for"""
    t = re.sub(r"[\[【].*?[\]】]", " ", title)
    artist_t = None
    m = re.match(r"^(.*?)(?:^|\s)['‘\"“](.+?)['’\"”](?=\s|$)(.*)$", t.strip())
    if m:
        if m.group(1).strip():
            artist_t = m.group(1).strip()
        t = m.group(2) + " " + m.group(3)
    if artist_t is None:
        m = re.match(r"^(.+?)\s+[-_–]\s+(.+)$", t.strip())
        if m:
            artist_t, t = m.group(1).strip(), m.group(2)
    t = re.sub(r"(?i)\b(official|music video|m/?v|lyrics?( video)?|audio|visualizer|performance video|live clip)\b", " ", t)
    main = _ly_clean(re.sub(r"\(.*?\)+|（.*?）", " ", t))
    inner = next((x for x in (_ly_clean(g) for g in re.findall(r"\(([^()]+)\)", t))
                  if x and not re.match(r"(?i)^(feat|ft|prod|with|from|ost)\b", x)), None)
    ch = re.sub(r"(?i)vevo|official|\bchannel\b", " ", re.sub(r" - Topic$", "", channel))
    ch_main = _ly_clean(re.sub(r"[\[(（].*?[\])）]", " ", ch))
    m = re.search(r"[\[(（]([^\])）]+)[\])）]", ch)
    ch_inner = _ly_clean(m.group(1)) if m else None
    artists = []
    for a in (_ly_clean(re.sub(r"\(.*?\)", " ", artist_t)) if artist_t else None, ch_inner, ch_main):
        if a and a not in artists:
            artists.append(a)
    titles = []
    for x in (main or None, inner):
        if x and x not in titles:
            titles.append(x)
    return titles, artists


def lyrics_queries(title, channel):
    titles, artists = _song_parts(title, channel)
    out = []
    for a in artists[:2]:
        for x in titles:
            out.append(f"{x} {a}")
    if titles:
        out.append(titles[0])
    return list(dict.fromkeys(out))


def lyrics_lrc(text):
    """[[ms, words]] from "[01:02.34] words" lines (a line may carry several times)"""
    out = []
    for line in text.splitlines():
        stamps = list(re.finditer(r"\[(\d+):(\d+(?:\.\d+)?)\]", line))
        if not stamps:
            continue
        words = line[stamps[-1].end():].strip()
        for s in stamps:
            out.append([int(s.group(1)) * 60000 + int(float(s.group(2)) * 1000), words])
    return sorted(out, key=lambda x: x[0])


def _ly_key(lines):
    """the same timed words, however they were spaced"""
    return tuple((ms // 100, re.sub(r"\W", "", w.lower())) for ms, w in lines[:10])


def _ly_plain(text):
    """lines from a lyric text that has no timed stamps"""
    out = []
    for line in (text or "").splitlines():
        line = line.strip()
        if not line or re.match(r"^\[[A-Za-z]+:.*\]$", line):
            continue
        out.append([0, line])
    return out


def _lyrics_lrclib(title, artist, length):
    """LRCLIB (synced and plain). None when it has no match or does not answer."""
    titles, artists = _song_parts(title, artist)
    # free-text queries first, then the separate track/artist fields (they tolerate extra words in a title)
    tries = [{"q": q} for q in lyrics_queries(title, artist)[:3]]
    for a in artists[:2]:
        for x in titles[:2]:
            tries.append({"track_name": x, "artist_name": a})
        tries.append({"track_name": titles[0] if titles else title})
    seen = set()
    for params in tries:
        sig = tuple(sorted(params.items()))
        if sig in seen:
            continue
        seen.add(sig)
        q = " ".join(params.values())
        try:
            req = urllib.request.Request("https://lrclib.net/api/search?" + urllib.parse.urlencode(params), headers={"User-Agent": LYRICS_UA})
            with urllib.request.urlopen(req, timeout=8) as r:
                found = json.loads(r.read(3_000_000))
        except Exception:
            continue
        found = [x for x in found if isinstance(x, dict) and not x.get("instrumental")] if isinstance(found, list) else []
        named = lambda x: len(_ly_clean(x.get("trackName") or "")) >= 3 and _ly_clean(x.get("trackName") or "").lower() in q.lower()
        # LRCLIB keeps copies: the song's timed words uploaded again under a music video's length (or
        # any other). The same words under many lengths belong to the length most of them give
        groups = {}
        for x in found:
            lines = lyrics_lrc((x.get("syncedLyrics") or "").strip())
            if not any(w for _, w in lines) or not isinstance(x.get("duration"), (int, float)):
                continue
            g = groups.setdefault(_ly_key(lines), {"lines": lines, "lens": [], "named": False})
            g["lens"].append(round(x["duration"]))
            g["named"] = g["named"] or named(x)
        for g in groups.values():
            ls = sorted(g["lens"])
            g["len"] = max(set(ls), key=lambda d: (ls.count(d), -abs(d - ls[len(ls) // 2])))
        pick = None
        if groups:
            # first the timing made for this very recording, then words whose copies only say so
            near = [g for g in groups.values() if length and abs(g["len"] - length) <= 2]
            copy = [g for g in groups.values() if length and any(abs(d - length) <= 5 for d in g["lens"])]
            # a music video a little longer than the song (up to 90 s): the song's timing, the page nudges it
            mv = [g for g in groups.values() if g["named"] and length and 0 < length - g["len"] <= 90]
            pool = near or copy or mv or ([g for g in groups.values()] if not length else [])
            if pool:
                pick = max(pool, key=lambda g: (len(g["lens"]), g["named"]))
        if pick:
            return {"synced": True, "lines": pick["lines"], "len": pick["len"]}
        plain = next((x for x in found if (x.get("plainLyrics") or "").strip()
                      and (named(x) or (length and isinstance(x.get("duration"), (int, float)) and abs(x["duration"] - length) <= 5))), None)
        if plain:
            lines = [[0, l.strip()] for l in plain["plainLyrics"].splitlines()]
            if any(l[1] for l in lines):
                return {"synced": False, "lines": lines}
    return None


def _lyrics_netease(title, artist, length):
    """NetEase Cloud Music: search for the song, then its LRC lyric. None when no match."""
    titles, artists = _song_parts(title, artist)
    nt = [_norm_t(x) for x in titles if _norm_t(x)]
    na = [_norm_t(x) for x in artists if _norm_t(x)]
    hdr = {"User-Agent": BROWSER_UA, "Referer": "https://music.163.com/"}
    for q in lyrics_queries(title, artist)[:2]:
        try:
            u = "https://music.163.com/api/search/get?" + urllib.parse.urlencode({"s": q, "type": 1, "limit": 6, "offset": 0})
            with urllib.request.urlopen(urllib.request.Request(u, headers=hdr), timeout=8) as r:
                d = json.loads(r.read(1_500_000))
            songs = ((d.get("result") or {}).get("songs") or []) if isinstance(d.get("result"), dict) else []
        except Exception:
            continue
        scored = []
        for sg in songs:
            if not isinstance(sg, dict) or not sg.get("id"):
                continue
            name = _norm_t(sg.get("name") or "")
            singers = [_norm_t(a.get("name") or "") for a in (sg.get("artists") or []) if isinstance(a, dict)]
            title_ok = bool(name) and any(name == t or name in t or t in name for t in nt)
            artist_ok = not na or any(s and any(s == a or (min(len(s), len(a)) >= 3 and (s in a or a in s)) for a in artists) for s in singers) or not singers
            dur = (sg.get("duration") or 0) / 1000.0
            close = bool(length and dur and abs(dur - length) <= 5)
            if not title_ok and not close:
                continue
            scored.append((title_ok, artist_ok, close, -abs(dur - length) if length and dur else 0, sg))
        scored.sort(key=lambda x: x[:4], reverse=True)
        for _, _, _, _, sg in scored[:2]:
            try:
                u = f"https://music.163.com/api/song/lyric?id={int(sg['id'])}&lv=1&kv=1&tv=-1"
                with urllib.request.urlopen(urllib.request.Request(u, headers=hdr), timeout=8) as r:
                    d = json.loads(r.read(1_500_000))
                lrc = ((d.get("lrc") or {}).get("lyric") or "").strip()
            except Exception:
                continue
            lines = lyrics_lrc(lrc)
            if any(w for _, w in lines):
                dur = int(round((sg.get("duration") or 0) / 1000.0)) or None
                return {"synced": True, "lines": lines, "len": dur}
            plain = _ly_plain(lrc)
            if plain:
                return {"synced": False, "lines": plain}
    return None


def _lyrics_ovh(title, artist, length):
    """lyrics.ovh: plain lyrics only. None when no match."""
    titles, artists = _song_parts(title, artist)
    if not titles or not artists:
        return None
    u = "https://api.lyrics.ovh/v1/" + urllib.parse.quote(artists[0]) + "/" + urllib.parse.quote(titles[0])
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": LYRICS_UA}), timeout=8) as r:
            d = json.loads(r.read(1_500_000))
    except Exception:
        return None
    lines = _ly_plain(d.get("lyrics") or "")
    return {"synced": False, "lines": lines} if lines else None


def _lyrics_kugou(title, artist, length):
    """Kugou: search for the song, then its LRC lyric (mostly timed). None when no match."""
    import base64
    titles, artists = _song_parts(title, artist)
    nt = [_norm_t(x) for x in titles if _norm_t(x)]
    na = [_norm_t(x) for x in artists if _norm_t(x)]
    hdr = {"User-Agent": BROWSER_UA, "Referer": "https://www.kugou.com/"}
    for q in lyrics_queries(title, artist)[:2]:
        try:
            u = "https://krcs.kugou.com/search?" + urllib.parse.urlencode({"ver": 1, "man": "yes", "client": "mobi", "keyword": q})
            with urllib.request.urlopen(urllib.request.Request(u, headers=hdr), timeout=8) as r:
                d = json.loads(r.read(1_500_000))
            cands = d.get("candidates") or []
        except Exception:
            continue
        scored = []
        for c in cands:
            if not isinstance(c, dict) or not c.get("id") or not c.get("accesskey"):
                continue
            name = _norm_t(c.get("song") or "")
            singer = _norm_t(c.get("singer") or "")
            title_ok = bool(name) and any(name == t or name in t or t in name for t in nt)
            artist_ok = not na or any(a and (a in singer or (len(singer) >= 2 and singer in a)) for a in na)
            dur = (c.get("duration") or 0) / 1000.0
            close = bool(length and dur and abs(dur - length) <= 5)
            if not title_ok and not close:
                continue
            scored.append((title_ok, artist_ok, close, -abs(dur - length) if length and dur else 0, c))
        scored.sort(key=lambda x: x[:4], reverse=True)
        for _, _, _, _, c in scored[:2]:
            try:
                u = "https://lyrics.kugou.com/download?" + urllib.parse.urlencode({
                    "ver": 1, "client": "pc", "id": c["id"], "accesskey": c.get("accesskey") or "", "fmt": "lrc", "charset": "utf8"})
                with urllib.request.urlopen(urllib.request.Request(u, headers=hdr), timeout=8) as r:
                    dd = json.loads(r.read(1_500_000))
                raw = dd.get("content") or ""
                text = base64.b64decode(raw).decode("utf-8", "replace") if raw else ""
            except Exception:
                continue
            lines = [[ms, w] for ms, w in lyrics_lrc(text)
                     if not re.search(r"(?i)Vemus|本歌曲翻唱由|酷狗|kugou", w)]
            if any(w for _, w in lines):
                dur = int(round((c.get("duration") or 0) / 1000.0)) or None
                return {"synced": True, "lines": lines, "len": dur}
            plain = _ly_plain(text)
            if any(w for _, w in plain):
                return {"synced": False, "lines": plain}
    return None


def _vtt_lyrics(text):
    """[[ms, words]] from a WebVTT track (the video's own captions as a last lyric source)"""
    import html as _html
    out = []
    ts = re.compile(r"^\s*(?:(\d+):)?(\d{1,2}):(\d{2})[.,](\d{1,3})\s*-->")
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    i = 0
    while i < len(lines):
        m = ts.match(lines[i])
        if not m:
            i += 1
            continue
        ms = (int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + int(m.group(3))) * 1000 + int((m.group(4) + "00")[:3])
        i += 1
        buf = []
        while i < len(lines) and lines[i].strip():
            w = _html.unescape(re.sub(r"<[^>]*>", "", lines[i])).strip()
            if w:
                buf.append(w)
            i += 1
        w = re.sub(r"\s+", " ", " ".join(buf)).strip()
        if not w or re.fullmatch(r"\[.*\]", w) or not re.sub(r"[^\w]", "", w):
            continue
        if out and out[-1][1] == w:
            continue
        out.append([ms, w])
    return out


def _lyrics_youtube_caption(vid, length=0):
    """The video's own captions when every lyric site failed. None when it has none."""
    if not vid or not re.fullmatch(r"[\w-]{11}", vid):
        return None
    try:
        tracks = eng_caption_list(vid) or []
    except Exception:
        tracks = []
    if not tracks:
        return None
    # manual captions first, then auto-generated ones
    tracks = sorted(tracks, key=lambda t: 1 if t.get("kind") == "asr" else 0)
    for tr in tracks[:2]:
        try:
            raw = eng_caption(vid, label=tr.get("label") or "")
            text = raw.decode("utf-8", "replace") if isinstance(raw, (bytes, bytearray)) else str(raw)
        except Exception:
            continue
        lines = _vtt_lyrics(text)
        if any(w for _, w in lines):
            return {"synced": True, "lines": lines, "len": int(length) or None}
    return None


def music_lyrics(title, artist, length, vid=""):
    """{synced, lines, len}: LRCLIB first; if it has nothing, NetEase, Kugou and lyrics.ovh run together
    and the first timed result wins, then the video's own captions as a last resort. A failing source is skipped.
    len is the length of the recording the times were made for, so the page can tell a music video
    (an intro, an ending) from the song itself"""
    labels = {"lrclib": "LRCLIB", "netease": "NetEase", "kugou": "Kugou", "ovh": "lyrics.ovh", "yt": "YouTube CC"}
    usable = lambda r: bool(r and r.get("lines") and any(w for _, w in r["lines"]))
    try:
        r = _lyrics_lrclib(title, artist, length)
    except Exception as ex:
        log("music", f"lyrics lrclib FAIL {repr(ex)[:100]}")
        r = None
    if usable(r):
        r["source"] = labels["lrclib"]
        return r

    # LRCLIB missed: ask the other lyric sites at the same time, so a missing song stays quick
    from concurrent.futures import ThreadPoolExecutor, as_completed
    sources = (("netease", _lyrics_netease), ("kugou", _lyrics_kugou), ("ovh", _lyrics_ovh))
    ex = ThreadPoolExecutor(len(sources), thread_name_prefix="lyr")
    plain_pick = None
    try:
        futs = {ex.submit(fn, title, artist, length): name for name, fn in sources}
        try:
            for fut in as_completed(futs, timeout=12):
                name = futs[fut]
                try:
                    r = fut.result()
                except Exception as err:
                    log("music", f"lyrics {name} FAIL {repr(err)[:100]}")
                    continue
                if not usable(r):
                    continue
                r["source"] = labels[name]
                if r.get("synced"):
                    return r
                if plain_pick is None:
                    plain_pick = r
        except Exception:
            pass
    finally:
        ex.shutdown(wait=False, cancel_futures=True)
    if plain_pick:
        return plain_pick

    # still nothing: the video's own captions (manual first, auto-generated second)
    if vid:
        try:
            r = _lyrics_youtube_caption(vid, length)
        except Exception as err:
            log("music", f"lyrics yt FAIL {repr(err)[:100]}")
            r = None
        if usable(r):
            r["source"] = labels["yt"]
            return r
    return {"synced": False, "lines": []}


# A music video's sound is the song with more around it (an intro, a scene, an ending), so lyrics timed
# for the song run early on it. YouTube Music plays such a video as the song's own recording: the same
# title on an album or single of the same artist. Found the same way here: one album search, at most
# three albums opened (kept like any album). Versions are left alone: a live stage, a cover, a remix
# is what the listener chose.
SONG_KEEP = re.compile(r"(?i)live|cover|remix|acoustic|\bver\b|ver\.|version|perform|stage|practice|dance|sped|slowed|\binst|karaoke|"
                       r"piano|concert|fancam|teaser|relay|mashup|nightcore|medley|full album|playlist|커버|라이브|무대|직캠|교차|리믹스|연습")


def _norm_t(s):
    return re.sub(r"\W", "", re.sub(r"\(.*?\)|\[.*?\]|（.*?）", " ", s or "").lower())


def _album_cached(bid, hl, region):
    key = ("album", bid, hl, region)
    with music_lock:
        hit = music_cache.get(key)
    if hit and time.time() - hit[0] < MUSIC_TTL:
        return hit[1]
    out = music_album(bid, hl, region)
    with music_lock:
        music_cache[key] = (time.time(), out)
    return out


def music_song_of(title, channel, length, hl, region):
    """{song}: the recording on YouTube Music a music video is of, or {} (not found, or a version)"""
    if SONG_KEEP.search(title):
        return {}
    titles, artists = _song_parts(title, channel)
    want = {_norm_t(t) for t in titles} - {""}
    # the names in brackets too: "IU(아이유)", "RESCENE (리센느)" (YouTube Music shows either, by language)
    extra = re.findall(r"[(（]([^()（）]+)[)）]", title + " " + channel)
    # and each word of a name: "IVE 아이브" is the album's "IVE (아이브)"
    words = [w for x in artists + extra for w in x.split() if len(_norm_t(w)) >= 2]
    arts = [a for a in dict.fromkeys(_norm_t(x) for x in artists + extra + words) if a and not re.match(r"(?i)^(feat|ft|prod|official|mv|part)", a)]
    if not want or not arts:
        return {}

    def same_artist(x):
        x = _norm_t(x)
        return bool(x) and any(x == a or (min(len(x), len(a)) >= 4 and (x in a or a in x)) for a in arts)
    d = yt_call("search", {"query": f"{titles[0]} {artists[0]}", "params": M_ALBUMS}, music=True, hl=hl, region=region)
    opened = 0
    for a in [x for x in _m_cards(d) if x["kind"] == "album"][:8]:
        parts = [p.strip() for p in (a.get("sub") or "").split("•")]
        # "EP • RESCENE • 2024": the artists are between the kind and the year
        if not any(same_artist(p) for p in parts[1:-1] or parts):
            continue
        al = _album_cached(a["id"], hl, region)
        opened += 1
        for s in al.get("songs") or []:
            # the song can't be longer than its video (a few seconds of rounding aside)
            if s.get("len") and _norm_t(s["title"]) in want and (not length or s["len"] <= length + 3):
                return {"song": s}
        if opened >= 3:
            break
    return {}


def music_api(p, qs):
    """(status, answer) for /api/p/yt/music/<what>"""
    what = p.rsplit("/", 1)[-1]
    hl = qs.get("hl") or "en"
    hl = hl if re.fullmatch(r"[a-z]{2}(-[A-Za-z]{2,4})?", hl) else "en"
    region = (qs.get("region") or "IN").upper()
    region = region if re.fullmatch(r"[A-Z]{2}", region) else "IN"
    if what == "search":
        q = (qs.get("q") or "").strip()[:200]
        if not q:
            return 400, {"error": "no query"}
        key, fn = ("search", q, hl, region), lambda: music_search(q, hl, region)
    elif what in ("album", "artist"):
        bid = qs.get("id") or ""
        if not re.fullmatch(r"(MPRE|OLAK|UC|VL)[\w-]{8,60}", bid):
            return 400, {"error": "bad id"}
        key, fn = (what, bid, hl, region), (lambda: music_album(bid, hl, region)) if what == "album" else (lambda: music_artist(bid, hl, region))
    elif what == "mix":
        lid, vid = qs.get("list") or "", qs.get("v") or ""
        if not re.fullmatch(r"[\w-]{10,80}", lid) or (vid and not re.fullmatch(r"[\w-]{11}", vid)):
            return 400, {"error": "bad list"}
        key, fn = ("mix", lid, vid, hl, region), lambda: {"songs": music_mix(lid, vid, hl, region)}
    elif what == "lyrics":
        vid, title, artist = qs.get("v") or "", (qs.get("title") or "")[:300], (qs.get("artist") or "")[:200]
        try:
            length = max(0, int(qs.get("len") or 0))
        except ValueError:
            length = 0
        if not re.fullmatch(r"[\w-]{11}", vid) or not title:
            return 400, {"error": "bad song"}
        # kept under what LRCLIB is asked, not the video alone: a music video found by search comes with the
        # video's title and channel, the same video on an album or artist page with the song's title and artist
        key, fn = ("lyrics", vid, tuple(lyrics_queries(title, artist)[:3]), length), lambda: music_lyrics(title, artist, length, vid)
        refresh = bool(qs.get("r"))
    elif what == "song":
        vid, title, artist = qs.get("v") or "", (qs.get("title") or "")[:300], (qs.get("artist") or "")[:200]
        try:
            length = max(0, int(qs.get("len") or 0))
        except ValueError:
            length = 0
        if not re.fullmatch(r"[\w-]{11}", vid) or not title:
            return 400, {"error": "bad song"}
        title, artist = " ".join(title.split()), " ".join(artist.split())
        key, fn = ("song", vid, title, artist, length, hl, region), lambda: music_song_of(title, artist, length, hl, region)
    else:
        return 404, {"error": "unknown"}
    refresh = what == "lyrics" and bool(qs.get("r"))
    with music_lock:
        hit = music_cache.get(key)
    # an empty lyrics answer is remembered for 5 minutes only, so a later try asks the sources again
    ttl = MUSIC_TTL if (what != "lyrics" or (hit and hit[1].get("lines"))) else 300
    if not refresh and hit and time.time() - hit[0] < ttl:
        return 200, hit[1]
    try:
        out = fn()
    except Exception as ex:
        log("music", f"{what} FAIL {repr(ex)[:120]}")
        return (200, hit[1]) if hit else (502, {"error": "YouTube didn't answer"})
    with music_lock:
        # a retry that still finds nothing is not kept, so the next try is fresh too
        if not (refresh and what == "lyrics" and not (out.get("lines") or [])):
            music_cache[key] = (time.time(), out)
        if len(music_cache) > 2000:
            for k in sorted(music_cache, key=lambda k: music_cache[k][0])[:400]:
                music_cache.pop(k, None)
    return 200, out


# ---------- romanization (Latin letters) for the lyrics page ----------
_roman_cache = {}
_roman_lk = threading.Lock()
ROMAN_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"


def _roman_batch(lines):
    """transliterated lines via Google translate (dt=rm). Original line when it has none."""
    text = "\n".join(lines)
    if len(text) > 4500:
        half = len(lines) // 2
        return _roman_batch(lines[:half]) + _roman_batch(lines[half:])
    u = "https://translate.googleapis.com/translate_a/single?" + urllib.parse.urlencode(
        [("client", "gtx"), ("sl", "auto"), ("tl", "en"), ("dt", "t"), ("dt", "rm"), ("q", text)])
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": ROMAN_UA}), timeout=10) as r:
            d = json.loads(r.read(2_000_000))
        for e in (d[0] if isinstance(d, list) and d and isinstance(d[0], list) else []):
            if isinstance(e, list) and len(e) > 3 and isinstance(e[3], str) and e[3].strip():
                parts = e[3].split("\n")
                if len(parts) == len(lines):
                    return [p if p.strip() else l for p, l in zip(parts, lines)]
    except Exception as ex:
        log("music", "roman FAIL " + repr(ex)[:100])
    return list(lines)


def romanize_lines(b):
    """POST {"lines": [...]} -> {"r": [Latin-letter versions]}"""
    lines = b.get("lines")
    if not isinstance(lines, list) or not lines or len(lines) > 400:
        return 400, {"error": "Bad request"}
    lines = [str(x)[:300] for x in lines]
    key = tuple(lines)
    with _roman_lk:
        hit = _roman_cache.get(key)
    if hit is not None:
        return 200, {"r": hit}
    out = _roman_batch(lines)
    with _roman_lk:
        _roman_cache[key] = out
        if len(_roman_cache) > 400:
            _roman_cache.pop(next(iter(_roman_cache)))
    return 200, {"r": out}


def music_img(qs):
    """(status, content type, bytes): an album cover or artist picture, fetched for the browser"""
    u = qs.get("u") or ""
    pu = urllib.parse.urlparse(u)
    if pu.scheme != "https" or pu.hostname not in MUSIC_IMG_HOSTS:
        return 400, "text/plain", b"bad picture"
    try:
        with YT.open(urllib.request.Request(u, headers={"User-Agent": BROWSER_UA}), timeout=15) as r:
            ctype = r.headers.get("Content-Type") or ""
            body = r.read(3_000_000)
            if not ctype.startswith("image/") or not body:
                return 404, "text/plain", b"no picture"
            return 200, ctype, body
    except Exception as ex:
        log("music", f"img FAIL {repr(ex)[:100]}")
        return 404, "text/plain", b"no picture"
