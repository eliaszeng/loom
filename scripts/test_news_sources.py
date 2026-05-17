#!/usr/bin/env python3
"""
A股新闻/公告数据源调研测试脚本
测试三个数据源:
1. 巨潮资讯网 (cninfo.com.cn) — 公告 API
2. 东方财富 (eastmoney.com) — 新闻 API
3. 财联社 (cls.cn) — 快讯 API

用法: uv run scripts/test_news_sources.py
"""

import json
import sys
import time
from datetime import datetime

try:
    import requests
except ImportError:
    print("ERROR: requests not installed. Run: uv add requests")
    sys.exit(1)


HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}


def safe_get(url, **kwargs):
    kwargs.setdefault("timeout", 15)
    kwargs.setdefault("headers", HEADERS)
    try:
        return requests.get(url, **kwargs)
    except requests.exceptions.Timeout:
        print(f"  ⚠ 超时: {url}")
        return None
    except Exception as e:
        print(f"  ⚠ 异常: {e}")
        return None


def safe_post(url, **kwargs):
    kwargs.setdefault("timeout", 15)
    kwargs.setdefault("headers", HEADERS)
    try:
        return requests.post(url, **kwargs)
    except requests.exceptions.Timeout:
        print(f"  ⚠ 超时: {url}")
        return None
    except Exception as e:
        print(f"  ⚠ 异常: {e}")
        return None


def test_cninfo():
    """巨潮资讯网 — 公告 API 测试"""
    print("\n" + "=" * 60)
    print("1. 巨潮资讯网 (cninfo.com.cn) — 公告 API")
    print("=" * 60)
    results = []

    # 1.1 全量公告查询
    print("\n[测试 1.1] 全量公告查询 API")
    url = "http://www.cninfo.com.cn/new/hisAnnouncement/query"
    data = {
        "pageNum": 1, "pageSize": 5, "column": "szse", "tabName": "fulltext",
        "stock": "", "searchkey": "", "category": "", "trade": "",
        "seDate": "", "sortName": "", "sortType": "", "isHLtitle": "true",
    }
    headers = {
        **HEADERS,
        "Referer": "http://www.cninfo.com.cn/new/disclosure",
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        "X-Requested-With": "XMLHttpRequest",
    }
    resp = safe_post(url, data=data, headers=headers)
    if resp and resp.status_code == 200:
        j = resp.json()
        anns = j.get("announcements")
        if anns:
            print(f"  ✅ 成功! 返回 {len(anns)} 条, 总计 {j.get('totalRecordNum', '?')} 条")
            for a in anns[:3]:
                title = a.get("announcementTitle", "").replace("<em>", "").replace("</em>", "")
                ts = a.get("announcementTime", 0)
                dt = datetime.fromtimestamp(ts / 1000).strftime("%Y-%m-%d") if ts else ""
                print(f"    [{dt}] {title}")
            print(f"  字段: {list(anns[0].keys())}")
            results.append(("全量公告查询", "✅ OK"))
        else:
            results.append(("全量公告查询", "❌ 返回为空"))
    else:
        results.append(("全量公告查询", f"❌ HTTP {resp.status_code if resp else 'TIMEOUT'}"))

    time.sleep(1)

    # 1.2 个股关键词搜索
    print("\n[测试 1.2] 个股搜索 API (查询 orgId)")
    search_url = "http://www.cninfo.com.cn/new/information/topSearch/query"
    resp = safe_post(search_url, data={"keyWord": "平安银行"},
                     headers={**HEADERS, "Referer": "http://www.cninfo.com.cn/", "X-Requested-With": "XMLHttpRequest"})
    if resp and resp.status_code == 200:
        j = resp.json()
        if isinstance(j, list) and j:
            org = j[0]
            print(f"  ✅ 搜索成功: {org.get('zwjc')} | code={org.get('code')} | orgId={org.get('orgId')}")
            results.append(("个股搜索", "✅ OK"))
        else:
            results.append(("个股搜索", "❌ 返回为空"))
    else:
        results.append(("个股搜索", f"❌ 失败"))

    time.sleep(1)

    # 1.3 指定个股公告 (通过 stock=orgId)
    print("\n[测试 1.3] 指定个股公告 (stock=orgId)")
    if resp and resp.status_code == 200:
        j = resp.json()
        if isinstance(j, list) and j:
            org_id = j[0].get("orgId", "")
            data_stock = {**data, "stock": org_id}
            resp2 = safe_post(url, data=data_stock, headers=headers)
            if resp2 and resp2.status_code == 200:
                j2 = resp2.json()
                anns = j2.get("announcements")
                if anns:
                    print(f"  ✅ 成功! {len(anns)} 条")
                    for a in anns[:3]:
                        t = a.get("announcementTitle", "").replace("<em>", "").replace("</em>", "")
                        print(f"    - {t}")
                    results.append(("个股公告", "✅ OK"))
                else:
                    print(f"  ⚠ 返回为空 (可能需要更多参数)")
                    results.append(("个股公告", "⚠ 空 (stock格式可能需调整)"))

    return results


def test_eastmoney():
    """东方财富 — 新闻/公告 API 测试"""
    print("\n" + "=" * 60)
    print("2. 东方财富 (eastmoney.com) — 新闻 API")
    print("=" * 60)
    results = []

    # 2.1 7x24 快讯
    print("\n[测试 2.1] 7x24 快讯 API")
    url = "https://np-weblist.eastmoney.com/comm/web/getFastNewsList"
    params = {
        "client": "web", "biz": "web_724", "fastColumn": "",
        "sortEnd": "", "pageSize": 5, "req_trace": str(int(time.time() * 1000)),
    }
    resp = safe_get(url, params=params)
    if resp and resp.status_code == 200:
        j = resp.json()
        flist = j.get("data", {}).get("fastNewsList", [])
        if flist:
            print(f"  ✅ 成功! {len(flist)} 条快讯")
            for f in flist[:3]:
                print(f"    [{f.get('showTime', '')}] {f.get('title', '')[:60]}")
            print(f"  字段: {list(flist[0].keys())}")
            results.append(("7x24 快讯", "✅ OK"))
        else:
            results.append(("7x24 快讯", "❌ 空"))
    else:
        results.append(("7x24 快讯", "❌ 失败"))

    time.sleep(0.5)

    # 2.2 个股公告 API (np-anotice-stock)
    print("\n[测试 2.2] 个股公告 API (np-anotice-stock)")
    url2 = "https://np-anotice-stock.eastmoney.com/api/security/ann"
    params2 = {
        "page_size": 5, "page_index": 1, "ann_type": "A",
        "stock_list": "000001", "f_node": "0", "s_node": "0",
    }
    resp = safe_get(url2, params=params2)
    if resp and resp.status_code == 200:
        j = resp.json()
        alist = j.get("data", {}).get("list", [])
        if alist:
            print(f"  ✅ 成功! {len(alist)} 条公告")
            for a in alist[:3]:
                print(f"    [{a.get('notice_date', '')}] {a.get('title', '')}")
            print(f"  字段: {list(alist[0].keys())}")
            results.append(("个股公告", "✅ OK"))
        else:
            results.append(("个股公告", "❌ 空"))
    else:
        results.append(("个股公告", f"❌ HTTP {resp.status_code if resp else 'TIMEOUT'}"))

    time.sleep(0.5)

    # 2.3 财经资讯列表
    print("\n[测试 2.3] 财经资讯列表 (np-listapi)")
    url3 = "https://np-listapi.eastmoney.com/comm/web/getNewsByColumns"
    params3 = {"columns": "102", "pageSize": 5, "pageIndex": 0, "needContent": 0, "client": "web"}
    resp = safe_get(url3, params=params3)
    if resp and resp.status_code == 200:
        j = resp.json()
        dl = j.get("data", {})
        if isinstance(dl, dict) and dl.get("list"):
            print(f"  ✅ 成功! {len(dl['list'])} 条")
            results.append(("财经资讯列表", "✅ OK"))
        else:
            print(f"  ⚠ 返回: {json.dumps(j, ensure_ascii=False)[:200]}")
            results.append(("财经资讯列表", "⚠ 格式不符预期"))
    else:
        results.append(("财经资讯列表", f"❌ 超时/失败"))

    time.sleep(0.5)

    # 2.4 个股新闻搜索 (JSONP)
    print("\n[测试 2.4] 个股新闻搜索 (JSONP)")
    url4 = "https://search-api-web.eastmoney.com/search/jsonp"
    params4 = {
        "cb": "cb",
        "param": json.dumps({
            "uid": "", "keyword": "平安银行",
            "type": ["cmsArticleWebOld"],
            "client": "web", "clientType": "web", "clientVersion": "curr",
            "param": {"cmsArticleWebOld": {"searchScope": "default", "sort": "default", "pageIndex": 1, "pageSize": 3}},
        }),
    }
    resp = safe_get(url4, params=params4)
    if resp and resp.status_code == 200:
        text = resp.text
        if "(" in text:
            js = text[text.index("(") + 1 : text.rindex(")")]
            j = json.loads(js)
            articles = j.get("result", {}).get("cmsArticleWebOld", {}).get("list", [])
            if articles:
                print(f"  ✅ 成功! {len(articles)} 条新闻")
                for a in articles[:3]:
                    print(f"    - {a.get('title', '')}")
                results.append(("个股新闻搜索", "✅ OK (JSONP)"))
            else:
                results.append(("个股新闻搜索", "❌ 无数据"))
        else:
            results.append(("个股新闻搜索", "❌ 非JSONP"))
    else:
        results.append(("个股新闻搜索", "❌ 失败"))

    return results


def test_cls():
    """财联社 — 快讯 API 测试"""
    print("\n" + "=" * 60)
    print("3. 财联社 (cls.cn) — 快讯 API")
    print("=" * 60)
    results = []

    # 3.1 电报/快讯列表
    print("\n[测试 3.1] 电报/快讯 API (updateTelegraphList)")
    url = "https://www.cls.cn/nodeapi/updateTelegraphList"
    params = {"app": "CailianpressWeb", "os": "web", "sv": "8.4.6", "rn": 5}
    resp = safe_get(url, params=params, headers={**HEADERS, "Referer": "https://www.cls.cn/telegraph"})
    if resp and resp.status_code == 200:
        j = resp.json()
        rdata = j.get("data", {}).get("roll_data", [])
        if rdata:
            print(f"  ✅ 成功! {len(rdata)} 条快讯")
            for r in rdata[:3]:
                ts = r.get("ctime", 0)
                dt = datetime.fromtimestamp(int(ts)).strftime("%H:%M:%S") if ts else ""
                content = r.get("content", r.get("title", ""))[:80]
                print(f"    [{dt}] {content}")
            print(f"  字段数: {len(rdata[0].keys())} 个")
            print(f"  关键字段: title, content, ctime, stock_list, tags, subjects, level")
            results.append(("电报快讯", "✅ OK"))
        else:
            results.append(("电报快讯", "❌ 空"))
    else:
        results.append(("电报快讯", f"❌ HTTP {resp.status_code if resp else 'TIMEOUT'}"))

    time.sleep(0.5)

    # 3.2 新闻列表 (rollNewsList) - 可能已下线
    print("\n[测试 3.2] 新闻列表 API (rollNewsList)")
    url2 = "https://www.cls.cn/nodeapi/rollNewsList"
    params2 = {"app": "CailianpressWeb", "os": "web", "sv": "8.4.6", "rn": 5, "page": 1}
    resp = safe_get(url2, params=params2, headers={**HEADERS, "Referer": "https://www.cls.cn/"})
    if resp and resp.status_code == 200:
        j = resp.json()
        rdata = j.get("data", {}).get("roll_data", [])
        if rdata:
            print(f"  ✅ 成功! {len(rdata)} 条")
            results.append(("新闻列表", "✅ OK"))
        else:
            print(f"  ⚠ 200 但无数据")
            results.append(("新闻列表", "⚠ 无数据"))
    else:
        print(f"  ❌ HTTP {resp.status_code if resp else 'TIMEOUT'} (可能已下线)")
        results.append(("新闻列表", "❌ 404/不可用"))

    return results


def print_summary(cninfo_results, eastmoney_results, cls_results):
    """打印调研总结"""
    print("\n\n" + "=" * 70)
    print("📊 调研总结")
    print("=" * 70)

    all_results = [
        ("巨潮资讯网 (cninfo.com.cn)", cninfo_results, "无需认证, 免费"),
        ("东方财富 (eastmoney.com)", eastmoney_results, "无需认证, 免费"),
        ("财联社 (cls.cn)", cls_results, "无需认证, 免费"),
    ]
    for name, res, auth in all_results:
        print(f"\n📌 {name}")
        print(f"   认证: {auth}")
        for test_name, status in res:
            print(f"   {status} {test_name}")


if __name__ == "__main__":
    print("A股新闻/公告数据源调研测试")
    print(f"测试时间: {datetime.now()}")
    print(f"Python: {sys.version}")

    cninfo_results = test_cninfo()
    eastmoney_results = test_eastmoney()
    cls_results = test_cls()
    print_summary(cninfo_results, eastmoney_results, cls_results)
