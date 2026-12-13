#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""蛋播全源存活测试 v2 — 精简 UA 组，快速并发"""
import json, time, re, concurrent.futures as cf
import requests, urllib3
urllib3.disable_warnings()

UAS = {
    "mobile": "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
    "tvbox": "okhttp/4.9.3",
    "desktop": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
}

def probe(name, url, timeout=8, uas=None, expect=None):
    out = {"name": name, "url": url}
    for ua_name, ua in (uas or UAS).items():
        h = {"User-Agent": ua}
        try:
            t0 = time.time()
            r = requests.get(url, headers=h, timeout=timeout, verify=False)
            dt = time.time() - t0
            body = r.text[:300] if r.text else ""
            ok = r.status_code == 200
            content_ok = bool(re.search(r'"list"|"class"|"vod"|#EXTM3U|vod_|"code"|video', body))
            out[ua_name] = f"{r.status_code}|{dt:.1f}s|{'✓内容' if content_ok else '?空'}".lstrip()
        except Exception as e:
            out[ua_name] = f"✗{type(e).__name__[:12]}"
    return out

def main():
    cfg = json.load(open("sources.json", encoding="utf-8"))
    sources = []
    for cat in ["vod", "shortplay"]:
        for r in cfg[cat]:
            if r.get("enabled", True):
                sources.append((f"{'影视' if cat=='vod' else '短剧'}/{r['name']}", r["url"]))
    for r in cfg["resolvers"]:
        if r.get("enabled", True):
            sources.append((f"解析/{r['name']}", r["url"]))
    for r in cfg["danmaku"]:
        if r.get("enabled", True):
            sources.append((f"弹幕/{r['name']}", r["url"]))
    tvbox_only = {"tvbox": UAS["tvbox"]}
    for r in cfg["live"]:
        if not r.get("enabled", True):
            continue
        u = r.get("url") or ""
        if u:
            sources.append((f"直播/{r['name']}主线", u, tvbox_only))
        b = r.get("backup") or ""
        if b:
            sources.append((f"直播/{r['name']}备线", b, tvbox_only))
    print(f"共 {len(sources)} 个目标，开始并发探测...")
    t0 = time.time()
    results = []
    with cf.ThreadPoolExecutor(max_workers=25) as ex:
        futs = []
        for item in sources:
            n, u = item[0], item[1]
            uas = item[2] if len(item) > 2 else None
            to = 6 if uas else 8
            futs.append(ex.submit(probe, n, u, to, uas))
        for f in cf.as_completed(futs):
            results.append(f.result())
    print(f"完成，耗时 {time.time()-t0:.1f}s")
    results.sort(key=lambda x: x["name"])
    json.dump(results, open("source_probe_results.json","w",encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"\n{'名称':<16}|{'mobile':<20}|{'tvbox':<20}|{'desktop':<20}|判定")
    print("-"*95)
    ok_cnt = 0
    for r in results:
        codes = [str(r.get(k,"")) for k in UAS]
        ok = any(c.startswith("200") for c in codes)
        if ok: ok_cnt += 1
        verdict = "✅" if ok else "❌"
        print(f"{r['name']:<16}|{str(r.get('mobile','-')):<20}|{str(r.get('tvbox','-')):<20}|{str(r.get('desktop','-')):<20}|{verdict}")
    print(f"\n存活 {ok_cnt}/{len(results)}")

if __name__ == "__main__":
    main()
