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
    sources = [
        ("影视/大众","https://cdn.dzzyapi.com/api.php/provide/vod/"),
        ("影视/不语","http://38.76.202.248:8203/"),
        ("影视/芒果","https://caiji.mgzyapi.com/api.php/provide/vod/"),
        ("影视/巨量","https://api.juliang.live/api/provide/vod/"),
        ("影视/厂长","https://api.changzhang.tv/api.php/provide/vod/"),
        ("影视/猫眼","https://api.maoyanapi.top/api.php/provide/vod/"),
        ("影视/极速","https://jszyapi.com/api.php/provide/vod/"),
        ("影视/光速","https://api.guangsuapi.com/api.php/provide/vod/"),
        ("影视/魔都","https://www.mdzyapi.com/api.php/provide/vod/"),
        ("影视/非凡","http://api.ffzyapi.com/api.php/provide/vod/"),
        ("影视/西瓜","https://caiji.xgzyapi.com/api.php/provide/vod/"),
        ("影视/蛋蛋","https://post.cfysoft.cc/api.php/provide/vod/from/YYNB/"),
        ("影视/天堂","http://caiji.dyttzyapi.com/api.php/provide/vod/"),
        ("影视/红牛","https://www.hongniuzy2.com/api.php/provide/vod/"),
        ("影视/量子","https://cj.lziapi.com/api.php/provide/vod/at/json/"),
        ("影视/暴风","https://bfzyapi.com/api.php/provide/vod/"),
        ("影视/虎牙","https://www.huyaapi.com/api.php/provide/vod/at/json"),
        ("短剧/旺旺","https://api.wwzy.tv/api.php/provide/vod/"),
        ("解析/YYNB","https://json.cfysoft.cc/api/"),
        ("解析/69mini","https://jiexi.69mini.com/api/?key=ff95d2151c685b6587759f39792a1c36&url=https://v.qq.com"),
        ("解析/yparse","https://jx.yparse.com/index.php?url=https://v.qq.com"),
        ("解析/wolong","https://jx.wolongzywcdn.com:65/m3u8.php?url=https://v.qq.com"),
        ("解析/dmplay","https://dmplay.knowhub.vip/d?url=https://v.qq.com"),
        ("解析/抖音","https://videodl.opengl.top/api/v1/douyin/parse"),
        ("后端/Supabase","https://supabase.opengl.top/rest/v1/"),
        ("IPTV总表","https://danboxingqiu.cn/iptv.m3u"),
        ("自建源8000","http://38.76.202.248:8000/"),
        ("网站/看片狂人","https://kpkuang.fun/"),
        ("网站/SeedHub","https://sidhub.cc/"),
        ("网站/aikanbot","https://v.aikanbot.com/billboard.html"),
    ]
    tvbox_only = {"tvbox": UAS["tvbox"]}
    try:
        lr = json.load(open("live_resource.json", encoding="utf-8"))
        for r in lr:
            u = (r.get("url") or "").strip()
            if u and (r.get("url2") or "").strip():
                sources.append((f"直播/{r['name']}线1", u, tvbox_only))
    except Exception as e:
        print("直播加载失败:", e)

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
