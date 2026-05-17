"""
概念板块与产业链关系数据源调研测试脚本

测试以下数据来源：
1. 东方财富（akshare）概念板块 + 行业板块
2. 同花顺（akshare）概念板块 + 行业板块
3. 申万行业分类（akshare）
4. 中证指数（CSI）行业分类（akshare）
5. 国证指数（CNI）行业分类（akshare）
6. 富途概念板块（akshare）
7. 巨潮行业分类（akshare）
8. 雪球概念板块 API（直接 HTTP）

测试标的：贵州茅台（600519）、宁德时代（300750）
akshare 版本：>=1.18.60
"""

import time
import json
from datetime import datetime, timezone
from dataclasses import dataclass, field, asdict
from typing import Any, Optional

import akshare as ak
import pandas as pd
import httpx

pd.set_option("display.max_columns", None)
pd.set_option("display.max_colwidth", 80)
pd.set_option("display.width", 200)

# ── 测试标的 ──────────────────────────────────────────────────────────────────
TEST_STOCKS = ["600519", "300750"]  # 贵州茅台, 宁德时代
CONCEPT_NAME = "新能源"  # 用于测试概念板块成分股


@dataclass
class TestResult:
    """测试结果"""
    name: str
    category: str  # concept / industry / classification / api
    source: str  # em / ths / sw / csi / cni / cninfo / futu / xueqiu
    status: str = "pending"  # success / failed / timeout / partial
    error: Optional[str] = None
    row_count: int = 0
    col_names: list[str] = field(default_factory=list)
    sample_data: str = ""
    response_time_s: float = 0.0
    free: bool = True  # 是否免费
    notes: str = ""


# ── 1. 东方财富（akshare）概念板块 ──────────────────────────────────────────

def test_em_concept_list() -> TestResult:
    """获取东方财富概念板块列表"""
    r = TestResult(name="概念板块列表", category="concept", source="em")
    try:
        start = time.time()
        df = ak.stock_board_concept_name_em()
        r.response_time_s = time.time() - start
        r.row_count = len(df)
        r.col_names = list(df.columns)
        r.sample_data = df.head(5).to_string()
        r.status = "success"
        r.notes = f"共 {len(df)} 个概念板块"
    except Exception as e:
        r.status = "failed"
        r.error = f"{type(e).__name__}: {e}"
    return r


def test_em_concept_cons() -> TestResult:
    """获取指定概念板块成分股"""
    r = TestResult(name=f"概念成分股({CONCEPT_NAME})", category="concept", source="em")
    try:
        start = time.time()
        df = ak.stock_board_concept_cons_em(symbol=CONCEPT_NAME)
        r.response_time_s = time.time() - start
        r.row_count = len(df)
        r.col_names = list(df.columns)
        r.sample_data = df.head(5).to_string()
        r.status = "success"
        r.notes = f"'{CONCEPT_NAME}' 成分股 {len(df)} 只"
    except Exception as e:
        r.status = "failed"
        r.error = f"{type(e).__name__}: {e}"
    return r


def test_em_concept_spot() -> TestResult:
    """获取概念板块实时行情"""
    r = TestResult(name="概念板块实时行情", category="concept", source="em")
    try:
        start = time.time()
        df = ak.stock_board_concept_spot_em()
        r.response_time_s = time.time() - start
        r.row_count = len(df)
        r.col_names = list(df.columns)
        r.sample_data = df.head(5).to_string()
        r.status = "success"
    except Exception as e:
        r.status = "failed"
        r.error = f"{type(e).__name__}: {e}"
    return r


def test_em_industry_list() -> TestResult:
    """获取东方财富行业板块列表"""
    r = TestResult(name="行业板块列表", category="industry", source="em")
    try:
        start = time.time()
        df = ak.stock_board_industry_name_em()
        r.response_time_s = time.time() - start
        r.row_count = len(df)
        r.col_names = list(df.columns)
        r.sample_data = df.head(5).to_string()
        r.status = "success"
        r.notes = f"共 {len(df)} 个行业板块"
    except Exception as e:
        r.status = "failed"
        r.error = f"{type(e).__name__}: {e}"
    return r


def test_em_industry_cons() -> TestResult:
    """获取指定行业板块成分股"""
    r = TestResult(name="行业成分股(白酒)", category="industry", source="em")
    try:
        start = time.time()
        df = ak.stock_board_industry_cons_em(symbol="白酒")
        r.response_time_s = time.time() - start
        r.row_count = len(df)
        r.col_names = list(df.columns)
        r.sample_data = df.head(5).to_string()
        r.status = "success"
        r.notes = f"'白酒' 成分股 {len(df)} 只"
    except Exception as e:
        r.status = "failed"
        r.error = f"{type(e).__name__}: {e}"
    return r


# ── 2. 同花顺（akshare）概念板块 ──────────────────────────────────────────

def test_ths_concept_list() -> TestResult:
    """获取同花顺概念板块列表"""
    r = TestResult(name="同花顺概念板块列表", category="concept", source="ths")
    try:
        start = time.time()
        df = ak.stock_board_concept_name_ths()
        r.response_time_s = time.time() - start
        r.row_count = len(df)
        r.col_names = list(df.columns)
        r.sample_data = df.head(5).to_string()
        r.status = "success"
        r.notes = f"共 {len(df)} 个同花顺概念板块"
    except Exception as e:
        r.status = "failed"
        r.error = f"{type(e).__name__}: {e}"
    return r


def test_ths_concept_info() -> TestResult:
    """获取同花顺概念板块详细信息"""
    r = TestResult(name="同花顺概念板块信息", category="concept", source="ths")
    try:
        start = time.time()
        df = ak.stock_board_concept_info_ths(symbol=CONCEPT_NAME)
        r.response_time_s = time.time() - start
        r.row_count = len(df)
        r.col_names = list(df.columns)
        r.sample_data = df.head(5).to_string() if len(df) > 0 else "无数据"
        r.status = "success" if len(df) > 0 else "partial"
        r.notes = f"'{CONCEPT_NAME}' 相关个股 {len(df)} 只"
    except Exception as e:
        r.status = "failed"
        r.error = f"{type(e).__name__}: {e}"
    return r


def test_ths_industry_list() -> TestResult:
    """获取同花顺行业板块列表"""
    r = TestResult(name="同花顺行业板块列表", category="industry", source="ths")
    try:
        start = time.time()
        df = ak.stock_board_industry_name_ths()
        r.response_time_s = time.time() - start
        r.row_count = len(df)
        r.col_names = list(df.columns)
        r.sample_data = df.head(5).to_string()
        r.status = "success"
        r.notes = f"共 {len(df)} 个同花顺行业板块"
    except Exception as e:
        r.status = "failed"
        r.error = f"{type(e).__name__}: {e}"
    return r


def test_ths_concept_summary() -> TestResult:
    """获取同花顺概念板块成分股摘要"""
    r = TestResult(name="同花顺概念板块摘要", category="concept", source="ths")
    try:
        start = time.time()
        df = ak.stock_board_concept_summary_ths(symbol=CONCEPT_NAME)
        r.response_time_s = time.time() - start
        r.row_count = len(df)
        r.col_names = list(df.columns)
        r.sample_data = df.head(5).to_string() if len(df) > 0 else "无数据"
        r.status = "success" if len(df) > 0 else "partial"
    except Exception as e:
        r.status = "failed"
        r.error = f"{type(e).__name__}: {e}"
    return r


# ── 3. 申万行业分类 ──────────────────────────────────────────────────────

def test_sw_first_level() -> TestResult:
    """获取申万一级行业分类"""
    r = TestResult(name="申万一级行业", category="classification", source="sw")
    try:
        start = time.time()
        df = ak.sw_index_first_info()
        r.response_time_s = time.time() - start
        r.row_count = len(df)
        r.col_names = list(df.columns)
        r.sample_data = df.head(5).to_string()
        r.status = "success"
        r.notes = f"申万一级行业 {len(df)} 个"
    except Exception as e:
        r.status = "failed"
        r.error = f"{type(e).__name__}: {e}"
    return r


def test_sw_second_level() -> TestResult:
    """获取申万二级行业分类"""
    r = TestResult(name="申万二级行业", category="classification", source="sw")
    try:
        start = time.time()
        df = ak.sw_index_second_info()
        r.response_time_s = time.time() - start
        r.row_count = len(df)
        r.col_names = list(df.columns)
        r.sample_data = df.head(5).to_string()
        r.status = "success"
        r.notes = f"申万二级行业 {len(df)} 个"
    except Exception as e:
        r.status = "failed"
        r.error = f"{type(e).__name__}: {e}"
    return r


def test_sw_third_level() -> TestResult:
    """获取申万三级行业分类"""
    r = TestResult(name="申万三级行业", category="classification", source="sw")
    try:
        start = time.time()
        df = ak.sw_index_third_info()
        r.response_time_s = time.time() - start
        r.row_count = len(df)
        r.col_names = list(df.columns)
        r.sample_data = df.head(5).to_string()
        r.status = "success"
        r.notes = f"申万三级行业 {len(df)} 个"
    except Exception as e:
        r.status = "failed"
        r.error = f"{type(e).__name__}: {e}"
    return r


def test_sw_third_cons() -> TestResult:
    """获取申万三级行业成分股"""
    r = TestResult(name="申万三级行业成分股", category="classification", source="sw")
    try:
        # 先获取三级行业列表
        df_info = ak.sw_index_third_info()
        if len(df_info) == 0:
            r.status = "failed"
            r.error = "无法获取三级行业列表"
            return r
        # 取第一个行业的成分股
        first_code = str(df_info.iloc[0]["行业代码"])
        first_name = str(df_info.iloc[0]["行业名称"])
        start = time.time()
        df = ak.sw_index_third_cons(symbol=first_code)
        r.response_time_s = time.time() - start
        r.row_count = len(df)
        r.col_names = list(df.columns)
        r.sample_data = df.head(5).to_string()
        r.status = "success"
        r.notes = f"'{first_name}'({first_code}) 成分股 {len(df)} 只"
    except Exception as e:
        r.status = "failed"
        r.error = f"{type(e).__name__}: {e}"
    return r


# ── 4. 国证指数（CNI）行业分类 ──────────────────────────────────────────

def test_cni_index_all() -> TestResult:
    """获取国证指数列表"""
    r = TestResult(name="国证指数列表", category="classification", source="cni")
    try:
        start = time.time()
        df = ak.index_all_cni()
        r.response_time_s = time.time() - start
        r.row_count = len(df)
        r.col_names = list(df.columns)
        r.sample_data = df.head(5).to_string()
        r.status = "success"
        r.notes = f"国证指数 {len(df)} 个（含行业分类指数）"
    except Exception as e:
        r.status = "failed"
        r.error = f"{type(e).__name__}: {e}"
    return r


def test_cni_index_detail() -> TestResult:
    """获取国证行业指数详情"""
    r = TestResult(name="国证行业指数详情", category="classification", source="cni")
    try:
        # 尝试获取国证行业指数
        start = time.time()
        # 399395 = 国证芯片指数（示例行业指数）
        df = ak.index_detail_cni(symbol="399395")
        r.response_time_s = time.time() - start
        r.row_count = len(df)
        r.col_names = list(df.columns)
        r.sample_data = df.head(5).to_string()
        r.status = "success"
        r.notes = "以国证芯片(399395)为例"
    except Exception as e:
        r.status = "failed"
        r.error = f"{type(e).__name__}: {e}"
    return r


# ── 5. 巨潮行业分类（cninfo） ──────────────────────────────────────────────

def test_cninfo_industry_category() -> TestResult:
    """获取巨潮行业分类"""
    r = TestResult(name="巨潮行业分类", category="classification", source="cninfo")
    try:
        start = time.time()
        df = ak.stock_industry_category_cninfo(symbol="巨潮行业分类标准")
        r.response_time_s = time.time() - start
        r.row_count = len(df)
        r.col_names = list(df.columns)
        r.sample_data = df.head(5).to_string()
        r.status = "success"
        r.notes = f"巨潮行业分类 {len(df)} 条"
    except Exception as e:
        r.status = "failed"
        r.error = f"{type(e).__name__}: {e}"
    return r


def test_cninfo_industry_change() -> TestResult:
    """获取巨潮行业变更"""
    r = TestResult(name="巨潮行业变更", category="classification", source="cninfo")
    try:
        start = time.time()
        df = ak.stock_industry_change_cninfo(symbol="000858")  # 五粮液
        r.response_time_s = time.time() - start
        r.row_count = len(df)
        r.col_names = list(df.columns)
        r.sample_data = df.head(5).to_string()
        r.status = "success"
        r.notes = "以五粮液(000858)为例"
    except Exception as e:
        r.status = "failed"
        r.error = f"{type(e).__name__}: {e}"
    return r


# ── 6. 富途概念板块 ──────────────────────────────────────────────────────

def test_futu_concept() -> TestResult:
    """获取富途概念板块成分股"""
    r = TestResult(name="富途概念板块成分股", category="concept", source="futu")
    try:
        start = time.time()
        df = ak.stock_concept_cons_futu(symbol="新能源车")
        r.response_time_s = time.time() - start
        r.row_count = len(df)
        r.col_names = list(df.columns)
        r.sample_data = df.head(5).to_string()
        r.status = "success"
        r.notes = f"以'新能源车'为例，成分股 {len(df)} 只"
    except Exception as e:
        r.status = "failed"
        r.error = f"{type(e).__name__}: {e}"
    return r


# ── 7. 雪球概念板块 API ──────────────────────────────────────────────────

def test_xueqiu_concept_api() -> TestResult:
    """测试雪球概念板块 API"""
    r = TestResult(name="雪球概念板块API", category="api", source="xueqiu")
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Referer": "https://xueqiu.com/",
        }
        # 先访问主页获取 cookie
        with httpx.Client(timeout=15, follow_redirects=True) as client:
            client.get("https://xueqiu.com/", headers=headers)
            # 尝试获取概念板块列表
            url = "https://stock.xueqiu.com/v5/stock/screener/quote/list.json"
            params = {
                "page": 1,
                "size": 10,
                "order": "desc",
                "orderby": "percent",
                "order_by": "percent",
                "market": "CN",
                "type": "sh_sz",
            }
            start = time.time()
            resp = client.get(url, headers=headers, params=params)
            r.response_time_s = time.time() - start
            data = resp.json()
            if "data" in data and "list" in data["data"]:
                stocks = data["data"]["list"]
                r.row_count = len(stocks)
                if stocks:
                    r.col_names = list(stocks[0].keys())[:10]
                r.sample_data = json.dumps(stocks[:3], ensure_ascii=False, indent=2)[:500]
                r.status = "success"
                r.notes = f"返回 {len(stocks)} 条股票数据（需登录获取概念分类）"
            else:
                r.status = "partial"
                r.error = f"响应结构异常: {json.dumps(data, ensure_ascii=False)[:300]}"
                r.notes = "雪球概念板块需要登录态，无登录只能获取基础行情"
    except Exception as e:
        r.status = "failed"
        r.error = f"{type(e).__name__}: {e}"
    return r


def test_xueqiu_industry_api() -> TestResult:
    """测试雪球行业分类 API"""
    r = TestResult(name="雪球行业分类API", category="api", source="xueqiu")
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Referer": "https://xueqiu.com/",
        }
        with httpx.Client(timeout=15, follow_redirects=True) as client:
            client.get("https://xueqiu.com/", headers=headers)
            # 尝试行业分类
            url = "https://stock.xueqiu.com/v5/stock/screener/quote/list.json"
            params = {
                "page": 1,
                "size": 10,
                "order": "desc",
                "orderby": "percent",
                "market": "CN",
                "type": "sh_sz",
                "ind_code": "C27",  # 证监会医药制造业
            }
            start = time.time()
            resp = client.get(url, headers=headers, params=params)
            r.response_time_s = time.time() - start
            data = resp.json()
            if "data" in data and "data" in data["data"]:
                r.status = "success"
                r.row_count = data["data"].get("count", 0)
                r.notes = f"证监会行业C27筛选结果 {r.row_count} 条"
            else:
                r.status = "partial"
                r.error = f"响应: {json.dumps(data, ensure_ascii=False)[:300]}"
    except Exception as e:
        r.status = "failed"
        r.error = f"{type(e).__name__}: {e}"
    return r


# ── 8. 资金流向（概念+行业） ──────────────────────────────────────────────

def test_em_concept_fund_flow() -> TestResult:
    """获取概念板块资金流向"""
    r = TestResult(name="概念板块资金流向", category="concept", source="em")
    try:
        start = time.time()
        df = ak.stock_fund_flow_concept(symbol="即时")
        r.response_time_s = time.time() - start
        r.row_count = len(df)
        r.col_names = list(df.columns)
        r.sample_data = df.head(5).to_string()
        r.status = "success"
    except Exception as e:
        r.status = "failed"
        r.error = f"{type(e).__name__}: {e}"
    return r


def test_em_industry_fund_flow() -> TestResult:
    """获取行业板块资金流向"""
    r = TestResult(name="行业板块资金流向", category="industry", source="em")
    try:
        start = time.time()
        df = ak.stock_fund_flow_industry(symbol="即时")
        r.response_time_s = time.time() - start
        r.row_count = len(df)
        r.col_names = list(df.columns)
        r.sample_data = df.head(5).to_string()
        r.status = "success"
    except Exception as e:
        r.status = "failed"
        r.error = f"{type(e).__name__}: {e}"
    return r


# ── 9. 板块行情变动 ──────────────────────────────────────────────────────

def test_em_board_change() -> TestResult:
    """获取板块行情变动"""
    r = TestResult(name="板块行情变动", category="concept", source="em")
    try:
        start = time.time()
        df = ak.stock_board_change_em(symbol="概念板块")
        r.response_time_s = time.time() - start
        r.row_count = len(df)
        r.col_names = list(df.columns)
        r.sample_data = df.head(5).to_string()
        r.status = "success"
    except Exception as e:
        r.status = "failed"
        r.error = f"{type(e).__name__}: {e}"
    return r


# ── 10. 行业PE/估值 ─────────────────────────────────────────────────────

def test_cninfo_industry_pe() -> TestResult:
    """获取行业PE比率"""
    r = TestResult(name="行业PE比率", category="industry", source="cninfo")
    try:
        start = time.time()
        df = ak.stock_industry_pe_ratio_cninfo(symbol="证监会行业分类", date="20260501")
        r.response_time_s = time.time() - start
        r.row_count = len(df)
        r.col_names = list(df.columns)
        r.sample_data = df.head(5).to_string()
        r.status = "success"
    except Exception as e:
        r.status = "failed"
        r.error = f"{type(e).__name__}: {e}"
    return r


# ── 11. CLS 财联社概念 ──────────────────────────────────────────────────

def test_cls_info() -> TestResult:
    """获取财联社全球资讯（概念相关信息）"""
    r = TestResult(name="财联社全球资讯", category="concept", source="cls")
    try:
        start = time.time()
        df = ak.stock_info_global_cls(symbol="全部")
        r.response_time_s = time.time() - start
        r.row_count = len(df)
        r.col_names = list(df.columns)
        r.sample_data = df.head(3).to_string()
        r.status = "success"
        r.notes = "财联社资讯含概念标签，可用于概念提取"
    except Exception as e:
        r.status = "failed"
        r.error = f"{type(e).__name__}: {e}"
    return r


# ── 主测试流程 ─────────────────────────────────────────────────────────────

def run_all_tests() -> list[TestResult]:
    """运行所有测试"""
    tests = [
        # 东方财富
        test_em_concept_list,
        test_em_concept_cons,
        test_em_concept_spot,
        test_em_industry_list,
        test_em_industry_cons,
        test_em_concept_fund_flow,
        test_em_industry_fund_flow,
        test_em_board_change,
        # 同花顺
        test_ths_concept_list,
        test_ths_concept_info,
        test_ths_industry_list,
        test_ths_concept_summary,
        # 申万
        test_sw_first_level,
        test_sw_second_level,
        test_sw_third_level,
        test_sw_third_cons,
        # 国证
        test_cni_index_all,
        test_cni_index_detail,
        # 巨潮
        test_cninfo_industry_category,
        test_cninfo_industry_change,
        # 富途
        test_futu_concept,
        # 雪球
        test_xueqiu_concept_api,
        test_xueqiu_industry_api,
        # 其他
        test_cninfo_industry_pe,
        test_cls_info,
    ]

    results = []
    for i, test_fn in enumerate(tests, 1):
        name = test_fn.__doc__ or test_fn.__name__
        print(f"\n[{i}/{len(tests)}] 测试: {name}")
        result = test_fn()
        status_icon = {"success": "✅", "failed": "❌", "partial": "⚠️"}.get(result.status, "❓")
        print(f"  {status_icon} {result.status} | {result.row_count} 行 | {result.response_time_s:.2f}s")
        if result.error:
            print(f"  错误: {result.error[:200]}")
        results.append(result)
        time.sleep(1)  # 避免请求过快
    return results


def print_summary(results: list[TestResult]):
    """打印测试总结"""
    print("\n" + "=" * 100)
    print("  测试总结")
    print("=" * 100)

    # 按类别分组
    categories = {}
    for r in results:
        cat = r.category
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(r)

    cat_names = {
        "concept": "概念板块",
        "industry": "行业板块",
        "classification": "行业分类",
        "api": "第三方API",
    }

    success = sum(1 for r in results if r.status == "success")
    total = len(results)
    print(f"\n总计: {success}/{total} 成功")

    for cat, items in categories.items():
        print(f"\n--- {cat_names.get(cat, cat)} ---")
        for r in items:
            icon = {"success": "✅", "failed": "❌", "partial": "⚠️"}.get(r.status, "❓")
            print(f"  {icon} {r.name} [{r.source}] — {r.row_count} 行, {r.response_time_s:.2f}s")
            if r.notes:
                print(f"     {r.notes}")
            if r.error:
                print(f"     错误: {r.error[:150]}")


def save_results(results: list[TestResult], path: str):
    """保存测试结果为 JSON"""
    data = []
    for r in results:
        data.append({
            "name": r.name,
            "category": r.category,
            "source": r.source,
            "status": r.status,
            "error": r.error,
            "row_count": r.row_count,
            "col_names": r.col_names,
            "response_time_s": round(r.response_time_s, 2),
            "free": r.free,
            "notes": r.notes,
        })
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"\n结果已保存至: {path}")


if __name__ == "__main__":
    print("akshare 版本:", ak.__version__)
    print(f"测试时间: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}")
    print(f"测试标的: {TEST_STOCKS}")

    results = run_all_tests()
    print_summary(results)

    output_path = "C:/Users/wendy/projects/loom/data/concept_sources_test_results.json"
    save_results(results, output_path)
