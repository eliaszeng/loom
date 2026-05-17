"""
产业链/概念/板块数据 API 调研测试脚本
测试东方财富、同花顺、申万等平台的公开 API
"""
import json
import time
import requests
from datetime import datetime

RESULTS = {}

def test_api(name, url, params=None, headers=None, method="GET"):
    """通用 API 测试函数"""
    print(f"\n{'='*60}")
    print(f"测试: {name}")
    print(f"URL: {url}")
    print(f"Params: {params}")
    try:
        if method == "GET":
            resp = requests.get(url, params=params, headers=headers or {}, timeout=15)
        else:
            resp = requests.post(url, json=params, headers=headers or {}, timeout=15)
        print(f"状态码: {resp.status_code}")
        print(f"响应大小: {len(resp.content)} bytes")
        
        # 尝试解析 JSON
        try:
            data = resp.json()
            # 打印前500字符
            text = json.dumps(data, ensure_ascii=False, indent=2)
            print(f"JSON 解析成功，前500字符:\n{text[:500]}")
            RESULTS[name] = {
                "status": "success",
                "status_code": resp.status_code,
                "size_bytes": len(resp.content),
                "data_keys": list(data.keys()) if isinstance(data, dict) else "array",
                "sample": text[:2000],
            }
            return data
        except json.JSONDecodeError:
            print(f"非JSON响应，前300字符:\n{resp.text[:300]}")
            RESULTS[name] = {
                "status": "non_json",
                "status_code": resp.status_code,
                "size_bytes": len(resp.content),
                "sample": resp.text[:500],
            }
            return None
    except Exception as e:
        print(f"请求失败: {e}")
        RESULTS[name] = {"status": "error", "error": str(e)}
        return None


def main():
    # ============================================================
    # 1. 东方财富 - 概念板块列表
    # ============================================================
    # fs=m:90+t:3 表示概念板块
    data = test_api(
        "东方财富-概念板块列表",
        "http://push2.eastmoney.com/api/qt/clist/get",
        params={
            "pn": 1, "pz": 500, "po": 1, "np": 1,
            "fltt": 2, "invt": 2, "ut": "b2884a393a59ad64002292a3e90d46a5",
            "fs": "m:90+t:3",  # 概念板块
            "fields": "f1,f2,f3,f4,f12,f13,f14,f104,f105",
        },
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
    )
    if data and isinstance(data, dict) and "data" in data:
        d = data["data"]
        if d and "diff" in d:
            items = d["diff"]
            print(f"\n概念板块数量: {len(items)}")
            # f14=板块名称, f12=板块代码, f2=最新价, f3=涨跌幅, f104=上涨家数, f105=下跌家数
            for item in items[:5]:
                print(f"  {item.get('f14','?')} (代码:{item.get('f12','?')}) 涨跌幅:{item.get('f3','?')}%")
            RESULTS["东方财富-概念板块列表"]["count"] = len(items)
            RESULTS["东方财富-概念板块列表"]["sample_items"] = items[:5]

    time.sleep(0.5)

    # ============================================================
    # 2. 东方财富 - 概念板块成分股（以"人工智能"为例）
    # ============================================================
    # 先获取一个人工智能概念的代码
    # BK0800 = 人工智能概念
    data = test_api(
        "东方财富-概念板块成分股(人工智能BK0800)",
        "http://push2.eastmoney.com/api/qt/clist/get",
        params={
            "pn": 1, "pz": 20, "po": 1, "np": 1,
            "fltt": 2, "invt": 2, "ut": "b2884a393a59ad64002292a3e90d46a5",
            "fs": "b:BK0800",  # 概念板块成分股
            "fields": "f2,f3,f12,f14",
        },
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
    )
    if data and isinstance(data, dict) and "data" in data:
        d = data["data"]
        if d and "diff" in d:
            items = d["diff"]
            print(f"\n人工智能概念成分股数量: {d.get('total', len(items))}")
            for item in items[:5]:
                print(f"  {item.get('f14','?')} ({item.get('f12','?')})")

    time.sleep(0.5)

    # ============================================================
    # 3. 东方财富 - 行业板块列表（申万行业分类）
    # ============================================================
    # fs=m:90+t:2 表示行业板块
    data = test_api(
        "东方财富-行业板块列表",
        "http://push2.eastmoney.com/api/qt/clist/get",
        params={
            "pn": 1, "pz": 200, "po": 1, "np": 1,
            "fltt": 2, "invt": 2, "ut": "b2884a393a59ad64002292a3e90d46a5",
            "fs": "m:90+t:2",  # 行业板块
            "fields": "f1,f2,f3,f4,f12,f13,f14,f104,f105",
        },
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
    )
    if data and isinstance(data, dict) and "data" in data:
        d = data["data"]
        if d and "diff" in d:
            items = d["diff"]
            print(f"\n行业板块数量: {len(items)}")
            for item in items[:5]:
                print(f"  {item.get('f14','?')} (代码:{item.get('f12','?')})")
            RESULTS["东方财富-行业板块列表"]["count"] = len(items)

    time.sleep(0.5)

    # ============================================================
    # 4. 东方财富 - 行业板块成分股（以"半导体"为例）
    # ============================================================
    data = test_api(
        "东方财富-行业板块成分股(半导体BK1036)",
        "http://push2.eastmoney.com/api/qt/clist/get",
        params={
            "pn": 1, "pz": 20, "po": 1, "np": 1,
            "fltt": 2, "invt": 2, "ut": "b2884a393a59ad64002292a3e90d46a5",
            "fs": "b:BK1036",
            "fields": "f2,f3,f12,f14",
        },
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
    )

    time.sleep(0.5)

    # ============================================================
    # 5. 东方财富 - 板块详情接口
    # ============================================================
    data = test_api(
        "东方财富-板块详情(BK0800)",
        "http://push2.eastmoney.com/api/qt/stock/get",
        params={
            "secid": "90.BK0800",
            "ut": "b2884a393a59ad64002292a3e90d46a5",
            "fields": "f57,f58,f59,f107,f162,f167,f168,f169,f170,f171,f177,f531",
        },
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
    )

    time.sleep(0.5)

    # ============================================================
    # 6. 东方财富 - 产业链数据接口（如果有）
    # ============================================================
    data = test_api(
        "东方财富-产业链(行业细分)",
        "http://push2.eastmoney.com/api/qt/clist/get",
        params={
            "pn": 1, "pz": 500, "po": 1, "np": 1,
            "fltt": 2, "invt": 2, "ut": "b2884a393a59ad64002292a3e90d46a5",
            "fs": "m:90+t:3+f:!50",  # 过滤特定概念
            "fields": "f12,f14",
        },
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
    )

    time.sleep(0.5)

    # ============================================================
    # 7. 东方财富 - 板块涨跌排行
    # ============================================================
    data = test_api(
        "东方财富-概念板块涨跌排行",
        "http://push2.eastmoney.com/api/qt/clist/get",
        params={
            "pn": 1, "pz": 10, "po": 1, "np": 1,
            "fltt": 2, "invt": 2, "ut": "b2884a393a59ad64002292a3e90d46a5",
            "fs": "m:90+t:3",
            "fields": "f2,f3,f4,f12,f14,f104,f105,f128,f140,f141",
            "fid": "f3",  # 按涨跌幅排序
        },
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
    )

    time.sleep(0.5)

    # ============================================================
    # 8. 申万行业分类 API
    # ============================================================
    data = test_api(
        "申万宏源-一级行业分类",
        "https://www.swsindex.com/swindex.aspx",
        params={"type": "l1"},
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
    )

    time.sleep(0.5)

    # 申万指数 API
    data = test_api(
        "申万宏源-行业指数成分股",
        "https://www.swsindex.com/SwindexApi.aspx",
        params={
            "type": "swindex",
            "pageindex": 1,
            "pagesize": 100,
        },
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Referer": "https://www.swsindex.com/",
        },
    )

    time.sleep(0.5)

    # ============================================================
    # 9. 同花顺 - 产业链数据
    # ============================================================
    data = test_api(
        "同花顺-产业链概念",
        "http://q.10jqka.com.cn/gn/",
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "text/html,application/xhtml+xml",
        },
    )

    time.sleep(0.5)

    # 同花顺 iFinD API（通常需要付费）
    data = test_api(
        "同花顺-行业分类API",
        "http://q.10jqka.com.cn/thshy/",
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "text/html,application/xhtml+xml",
        },
    )

    time.sleep(0.5)

    # 同花顺概念板块
    data = test_api(
        "同花顺-概念板块",
        "http://q.10jqka.com.cn/gn/detail/code/301558/",
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        },
    )

    time.sleep(0.5)

    # ============================================================
    # 10. 东方财富 - 板块资金流向
    # ============================================================
    data = test_api(
        "东方财富-板块资金流向",
        "http://push2.eastmoney.com/api/qt/clist/get",
        params={
            "pn": 1, "pz": 10, "po": 1, "np": 1,
            "fltt": 2, "invt": 2, "ut": "b2884a393a59ad64002292a3e90d46a5",
            "fs": "m:90+t:3",
            "fields": "f2,f3,f12,f14,f62,f184,f66,f69,f72,f75,f78,f81",
        },
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
    )
    # f62=主力净流入, f184=主力净流入占比, f66=超大单净流入, f69=超大单净流入占比
    # f72=大单净流入, f75=大单净流入占比, f78=中单净流入, f81=小单净流入

    time.sleep(0.5)

    # ============================================================
    # 11. akshare 测试（如果已安装）
    # ============================================================
    try:
        import akshare as ak
        print("\n" + "="*60)
        print("测试: akshare-概念板块")
        try:
            df = ak.stock_board_concept_name_em()
            print(f"概念板块数量: {len(df)}")
            print(f"列: {list(df.columns)}")
            print(df.head(5).to_string())
            RESULTS["akshare-概念板块"] = {
                "status": "success",
                "count": len(df),
                "columns": list(df.columns),
                "sample": df.head(5).to_json(force_ascii=False),
            }
        except Exception as e:
            print(f"akshare概念板块失败: {e}")
            RESULTS["akshare-概念板块"] = {"status": "error", "error": str(e)}

        time.sleep(0.5)

        print("\n" + "="*60)
        print("测试: akshare-行业板块")
        try:
            df = ak.stock_board_industry_name_em()
            print(f"行业板块数量: {len(df)}")
            print(f"列: {list(df.columns)}")
            print(df.head(5).to_string())
            RESULTS["akshare-行业板块"] = {
                "status": "success",
                "count": len(df),
                "columns": list(df.columns),
                "sample": df.head(5).to_json(force_ascii=False),
            }
        except Exception as e:
            print(f"akshare行业板块失败: {e}")
            RESULTS["akshare-行业板块"] = {"status": "error", "error": str(e)}

        time.sleep(0.5)

        print("\n" + "="*60)
        print("测试: akshare-申万行业分类")
        try:
            df = ak.sw_index_first_info()
            print(f"申万一级行业数量: {len(df)}")
            print(f"列: {list(df.columns)}")
            print(df.head(5).to_string())
            RESULTS["akshare-申万一级行业"] = {
                "status": "success",
                "count": len(df),
                "columns": list(df.columns),
                "sample": df.head(5).to_json(force_ascii=False),
            }
        except Exception as e:
            print(f"akshare申万行业失败: {e}")
            RESULTS["akshare-申万一级行业"] = {"status": "error", "error": str(e)}

        time.sleep(0.5)

        # akshare 概念成分股
        print("\n" + "="*60)
        print("测试: akshare-概念成分股(人工智能)")
        try:
            df = ak.stock_board_concept_cons_em(symbol="人工智能")
            print(f"人工智能概念成分股数量: {len(df)}")
            print(f"列: {list(df.columns)}")
            print(df.head(5).to_string())
            RESULTS["akshare-概念成分股(人工智能)"] = {
                "status": "success",
                "count": len(df),
                "columns": list(df.columns),
            }
        except Exception as e:
            print(f"akshare概念成分股失败: {e}")
            RESULTS["akshare-概念成分股(人工智能)"] = {"status": "error", "error": str(e)}

        time.sleep(0.5)

        # akshare 同花顺概念
        print("\n" + "="*60)
        print("测试: akshare-同花顺概念板块")
        try:
            df = ak.stock_board_concept_name_ths()
            print(f"同花顺概念板块数量: {len(df)}")
            print(f"列: {list(df.columns)}")
            print(df.head(5).to_string())
            RESULTS["akshare-同花顺概念板块"] = {
                "status": "success",
                "count": len(df),
                "columns": list(df.columns),
                "sample": df.head(5).to_json(force_ascii=False),
            }
        except Exception as e:
            print(f"akshare同花顺概念失败: {e}")
            RESULTS["akshare-同花顺概念板块"] = {"status": "error", "error": str(e)}

        time.sleep(0.5)

        # akshare 同花顺行业
        print("\n" + "="*60)
        print("测试: akshare-同花顺行业板块")
        try:
            df = ak.stock_board_industry_name_ths()
            print(f"同花顺行业板块数量: {len(df)}")
            print(f"列: {list(df.columns)}")
            print(df.head(5).to_string())
            RESULTS["akshare-同花顺行业板块"] = {
                "status": "success",
                "count": len(df),
                "columns": list(df.columns),
                "sample": df.head(5).to_json(force_ascii=False),
            }
        except Exception as e:
            print(f"akshare同花顺行业失败: {e}")
            RESULTS["akshare-同花顺行业板块"] = {"status": "error", "error": str(e)}

    except ImportError:
        print("\nakshare 未安装，跳过 akshare 测试")

    # ============================================================
    # 12. 东方财富 - 行业细分（产业链尝试）
    # ============================================================
    time.sleep(0.5)
    # 尝试获取特定概念的上下游
    data = test_api(
        "东方财富-概念关联(新能源汽车)",
        "http://push2.eastmoney.com/api/qt/clist/get",
        params={
            "pn": 1, "pz": 500, "po": 1, "np": 1,
            "fltt": 2, "invt": 2, "ut": "b2884a393a59ad64002292a3e90d46a5",
            "fs": "m:90+t:3",
            "fields": "f12,f14",
            "fid": "f3",
        },
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
    )

    # ============================================================
    # 13. 龙虎榜 / 产业链图谱 API 探测
    # ============================================================
    time.sleep(0.5)
    data = test_api(
        "东方财富-产业链图谱API(探测)",
        "http://emweb.securities.eastmoney.com/PC_HSF10/IndustryChain/PageAjax",
        params={"code": "BK0800"},
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Referer": "http://emweb.securities.eastmoney.com/",
        },
    )

    time.sleep(0.5)
    data = test_api(
        "东方财富-F10行业分类",
        "http://emweb.securities.eastmoney.com/PC_HSF10/CompanySurvey/PageAjax",
        params={"code": "SZ000001"},
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Referer": "http://emweb.securities.eastmoney.com/",
        },
    )

    # ============================================================
    # 保存结果
    # ============================================================
    print("\n\n" + "="*60)
    print("所有测试完成")
    print("="*60)
    
    with open("scripts/industry_api_results.json", "w", encoding="utf-8") as f:
        json.dump(RESULTS, f, ensure_ascii=False, indent=2)
    print("结果已保存到 scripts/industry_api_results.json")


if __name__ == "__main__":
    main()
