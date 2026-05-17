"""
akshare 产业链/概念板块/行业分类 API 深度调研脚本
测试以下 API：
1. stock_board_concept_name_em — 概念板块列表
2. stock_board_concept_cons_em — 概念板块成分股
3. stock_board_industry_name_em — 行业板块列表
4. stock_board_industry_cons_em — 行业板块成分股
5. stock_board_concept_hist_em — 概念板块历史行情
6. 产业链相关 API 探索

输出：中文调研报告到 docs/industry_concept_research.md
"""

import akshare as ak
import pandas as pd
import time
import json
import os
from datetime import datetime

pd.set_option("display.max_columns", None)
pd.set_option("display.max_colwidth", 80)
pd.set_option("display.width", 300)

# ── 结果收集 ──────────────────────────────────────────────
results = []


def record(name, desc, status, df, elapsed, params="", notes=""):
    """记录测试结果"""
    entry = {
        "api_name": name,
        "description": desc,
        "status": status,
        "rows": len(df) if df is not None else 0,
        "cols": len(df.columns) if df is not None else 0,
        "columns": list(df.columns) if df is not None else [],
        "dtypes": {col: str(df[col].dtype) for col in df.columns} if df is not None else {},
        "elapsed_s": round(elapsed, 2),
        "params": params,
        "notes": notes,
        "sample": df.head(5).to_dict("records") if df is not None else [],
    }
    results.append(entry)
    return entry


# ══════════════════════════════════════════════════════════════
# 1. stock_board_concept_name_em — 概念板块列表
# ══════════════════════════════════════════════════════════════
def test_concept_name():
    print("=" * 90)
    print("1. stock_board_concept_name_em — 概念板块列表")
    print("=" * 90)
    try:
        start = time.time()
        df = ak.stock_board_concept_name_em()
        elapsed = time.time() - start
        print(f"耗时: {elapsed:.2f}s")
        print(f"数据量: {len(df)} 行 x {len(df.columns)} 列")
        print(f"列名: {list(df.columns)}")
        print(f"数据类型:")
        for col in df.columns:
            print(f"  {col}: {df[col].dtype}")
        print(f"\n前 5 行:")
        print(df.head(5).to_string(index=False))
        record("stock_board_concept_name_em", "概念板块列表（东方财富）", "✅ 成功", df, elapsed)
        return df
    except Exception as e:
        print(f"❌ 调用失败: {e}")
        record("stock_board_concept_name_em", "概念板块列表（东方财富）", f"❌ 失败: {e}", None, 0)
        return None


# ══════════════════════════════════════════════════════════════
# 2. stock_board_concept_cons_em — 概念板块成分股
# ══════════════════════════════════════════════════════════════
def test_concept_cons(concept_name="人工智能"):
    print("\n" + "=" * 90)
    print(f"2. stock_board_concept_cons_em — 概念板块成分股（测试概念: {concept_name}）")
    print("=" * 90)
    try:
        start = time.time()
        df = ak.stock_board_concept_cons_em(symbol=concept_name)
        elapsed = time.time() - start
        print(f"耗时: {elapsed:.2f}s")
        print(f"数据量: {len(df)} 行 x {len(df.columns)} 列")
        print(f"列名: {list(df.columns)}")
        print(f"数据类型:")
        for col in df.columns:
            print(f"  {col}: {df[col].dtype}")
        print(f"\n前 5 行:")
        print(df.head(5).to_string(index=False))
        record("stock_board_concept_cons_em", f"概念板块成分股（东方财富）", "✅ 成功", df, elapsed,
               params=f"symbol='{concept_name}'")
        return df
    except Exception as e:
        print(f"❌ 调用失败: {e}")
        record("stock_board_concept_cons_em", "概念板块成分股（东方财富）", f"❌ 失败: {e}", None, 0,
               params=f"symbol='{concept_name}'")
        return None


# ══════════════════════════════════════════════════════════════
# 3. stock_board_industry_name_em — 行业板块列表
# ══════════════════════════════════════════════════════════════
def test_industry_name():
    print("\n" + "=" * 90)
    print("3. stock_board_industry_name_em — 行业板块列表")
    print("=" * 90)
    try:
        start = time.time()
        df = ak.stock_board_industry_name_em()
        elapsed = time.time() - start
        print(f"耗时: {elapsed:.2f}s")
        print(f"数据量: {len(df)} 行 x {len(df.columns)} 列")
        print(f"列名: {list(df.columns)}")
        print(f"数据类型:")
        for col in df.columns:
            print(f"  {col}: {df[col].dtype}")
        print(f"\n前 5 行:")
        print(df.head(5).to_string(index=False))
        record("stock_board_industry_name_em", "行业板块列表（东方财富）", "✅ 成功", df, elapsed)
        return df
    except Exception as e:
        print(f"❌ 调用失败: {e}")
        record("stock_board_industry_name_em", "行业板块列表（东方财富）", f"❌ 失败: {e}", None, 0)
        return None


# ══════════════════════════════════════════════════════════════
# 4. stock_board_industry_cons_em — 行业板块成分股
# ══════════════════════════════════════════════════════════════
def test_industry_cons(industry_name="半导体"):
    print("\n" + "=" * 90)
    print(f"4. stock_board_industry_cons_em — 行业板块成分股（测试行业: {industry_name}）")
    print("=" * 90)
    try:
        start = time.time()
        df = ak.stock_board_industry_cons_em(symbol=industry_name)
        elapsed = time.time() - start
        print(f"耗时: {elapsed:.2f}s")
        print(f"数据量: {len(df)} 行 x {len(df.columns)} 列")
        print(f"列名: {list(df.columns)}")
        print(f"数据类型:")
        for col in df.columns:
            print(f"  {col}: {df[col].dtype}")
        print(f"\n前 5 行:")
        print(df.head(5).to_string(index=False))
        record("stock_board_industry_cons_em", "行业板块成分股（东方财富）", "✅ 成功", df, elapsed,
               params=f"symbol='{industry_name}'")
        return df
    except Exception as e:
        print(f"❌ 调用失败: {e}")
        record("stock_board_industry_cons_em", "行业板块成分股（东方财富）", f"❌ 失败: {e}", None, 0,
               params=f"symbol='{industry_name}'")
        return None


# ══════════════════════════════════════════════════════════════
# 5. stock_board_concept_hist_em — 概念板块历史行情
# ══════════════════════════════════════════════════════════════
def test_concept_hist(concept_name="人工智能"):
    print("\n" + "=" * 90)
    print(f"5. stock_board_concept_hist_em — 概念板块历史行情（测试概念: {concept_name}）")
    print("=" * 90)
    try:
        start = time.time()
        df = ak.stock_board_concept_hist_em(
            symbol=concept_name,
            period="日k",
            start_date="20240101",
            end_date="20240131",
            adjust=""
        )
        elapsed = time.time() - start
        print(f"耗时: {elapsed:.2f}s")
        print(f"数据量: {len(df)} 行 x {len(df.columns)} 列")
        print(f"列名: {list(df.columns)}")
        print(f"数据类型:")
        for col in df.columns:
            print(f"  {col}: {df[col].dtype}")
        print(f"\n前 5 行:")
        print(df.head(5).to_string(index=False))
        record("stock_board_concept_hist_em", "概念板块历史行情（东方财富）", "✅ 成功", df, elapsed,
               params=f"symbol='{concept_name}', period='日k', start_date='20240101', end_date='20240131'")
        return df
    except Exception as e:
        print(f"❌ 调用失败: {e}")
        record("stock_board_concept_hist_em", "概念板块历史行情（东方财富）", f"❌ 失败: {e}", None, 0)
        return None


# ══════════════════════════════════════════════════════════════
# 6. 行业板块历史行情（补充测试）
# ══════════════════════════════════════════════════════════════
def test_industry_hist(industry_name="半导体"):
    print("\n" + "=" * 90)
    print(f"6. stock_board_industry_hist_em — 行业板块历史行情（测试行业: {industry_name}）")
    print("=" * 90)
    try:
        start = time.time()
        df = ak.stock_board_industry_hist_em(
            symbol=industry_name,
            period="日k",
            start_date="20240101",
            end_date="20240131",
            adjust=""
        )
        elapsed = time.time() - start
        print(f"耗时: {elapsed:.2f}s")
        print(f"数据量: {len(df)} 行 x {len(df.columns)} 列")
        print(f"列名: {list(df.columns)}")
        print(f"数据类型:")
        for col in df.columns:
            print(f"  {col}: {df[col].dtype}")
        print(f"\n前 5 行:")
        print(df.head(5).to_string(index=False))
        record("stock_board_industry_hist_em", "行业板块历史行情（东方财富）", "✅ 成功", df, elapsed,
               params=f"symbol='{industry_name}', period='日k', start_date='20240101', end_date='20240131'")
        return df
    except Exception as e:
        print(f"❌ 调用失败: {e}")
        record("stock_board_industry_hist_em", "行业板块历史行情（东方财富）", f"❌ 失败: {e}", None, 0)
        return None


# ══════════════════════════════════════════════════════════════
# 7. 产业链相关 API 探索
# ══════════════════════════════════════════════════════════════
def test_industry_chain():
    """探索 akshare 中与产业链相关的 API"""
    print("\n" + "=" * 90)
    print("7. 产业链相关 API 探索")
    print("=" * 90)

    # 7a. stock_board_concept_name_em 中搜索产业链相关概念
    print("\n--- 7a. 从概念板块中筛选产业链相关概念 ---")
    try:
        df_concepts = ak.stock_board_concept_name_em()
        chain_keywords = ["产业链", "供应链", "生态", "上游", "下游", "中游"]
        mask = df_concepts["板块名称"].str.contains("|".join(chain_keywords), na=False)
        chain_concepts = df_concepts[mask]
        print(f"找到 {len(chain_concepts)} 个产业链相关概念板块:")
        if len(chain_concepts) > 0:
            print(chain_concepts[["板块名称", "板块代码"]].head(20).to_string(index=False))
        else:
            print("（无匹配）")
        record("产业链概念筛选", "从概念板块中筛选产业链相关", "✅ 成功", chain_concepts, 0,
               notes="从 stock_board_concept_name_em 结果中用关键词筛选")
    except Exception as e:
        print(f"❌ 失败: {e}")

    # 7b. stock_board_industry_name_em — 行业分类体系
    print("\n--- 7b. 行业分类体系概览 ---")
    try:
        df_ind = ak.stock_board_industry_name_em()
        print(f"共 {len(df_ind)} 个行业板块")
        print("前 20 个行业:")
        print(df_ind[["板块名称", "板块代码"]].head(20).to_string(index=False))
        record("行业分类体系", "东方财富行业板块分类", "✅ 成功", df_ind, 0)
    except Exception as e:
        print(f"❌ 失败: {e}")

    # 7c. 尝试 stock_board_concept_info_em — 概念板块详细信息
    print("\n--- 7c. 尝试其他产业链相关 API ---")
    extra_apis = [
        ("stock_board_concept_info_em", "概念板块详细信息"),
        ("stock_board_industry_index_em", "行业板块指数"),
    ]
    for api_name, api_desc in extra_apis:
        try:
            func = getattr(ak, api_name, None)
            if func is None:
                print(f"  {api_name}: ❌ 不存在")
                record(api_name, api_desc, "❌ API 不存在", None, 0)
                continue
            print(f"\n  尝试调用 {api_name} ...")
            start = time.time()
            df = func()
            elapsed = time.time() - start
            print(f"  成功! {len(df)} 行, 列: {list(df.columns)}")
            print(df.head(5).to_string(index=False))
            record(api_name, api_desc, "✅ 成功", df, elapsed)
        except TypeError:
            # 可能需要参数，记录下来
            print(f"  {api_name}: ⚠️ 需要参数，跳过")
            record(api_name, api_desc, "⚠️ 需要参数", None, 0, notes="需要额外参数")
        except Exception as e:
            print(f"  {api_name}: ❌ {e}")
            record(api_name, api_desc, f"❌ {e}", None, 0)
        time.sleep(1)

    # 7d. 搜索所有 stock_board 相关函数
    print("\n--- 7d. akshare 中所有 stock_board 相关函数 ---")
    board_funcs = [attr for attr in dir(ak) if "stock_board" in attr]
    print(f"共找到 {len(board_funcs)} 个 stock_board 函数:")
    for f in board_funcs:
        print(f"  - {f}")
    record("stock_board_函数列表", "akshare中所有stock_board相关函数", "✅ 列出", None, 0,
           notes=f"共{len(board_funcs)}个: {', '.join(board_funcs)}")


# ══════════════════════════════════════════════════════════════
# 8. 补充：概念板块资金流向
# ══════════════════════════════════════════════════════════════
def test_concept_fund_flow():
    print("\n" + "=" * 90)
    print("8. 概念板块/行业板块资金流向（补充）")
    print("=" * 90)

    apis_to_try = [
        ("stock_fund_flow_concept", "概念板块资金流向"),
        ("stock_fund_flow_industry", "行业板块资金流向"),
    ]
    for api_name, api_desc in apis_to_try:
        try:
            func = getattr(ak, api_name, None)
            if func is None:
                print(f"  {api_name}: ❌ 不存在")
                record(api_name, api_desc, "❌ API 不存在", None, 0)
                continue
            print(f"\n  {api_name} ({api_desc}):")
            start = time.time()
            df = func()
            elapsed = time.time() - start
            print(f"  耗时: {elapsed:.2f}s, 数据量: {len(df)} 行 x {len(df.columns)} 列")
            print(f"  列名: {list(df.columns)}")
            print(f"  前 5 行:")
            print(df.head(5).to_string(index=False))
            record(api_name, api_desc, "✅ 成功", df, elapsed)
        except Exception as e:
            print(f"  {api_name}: ❌ {e}")
            record(api_name, api_desc, f"❌ {e}", None, 0)
        time.sleep(1)


# ══════════════════════════════════════════════════════════════
# 生成调研报告
# ══════════════════════════════════════════════════════════════
def generate_report():
    """生成中文 Markdown 调研报告"""
    os.makedirs(os.path.join(os.path.dirname(__file__), "..", "docs"), exist_ok=True)
    report_path = os.path.join(os.path.dirname(__file__), "..", "docs", "industry_concept_research.md")

    lines = []
    lines.append("# akshare 产业链/概念板块/行业分类 API 调研报告")
    lines.append("")
    lines.append(f"> 调研时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append(f"> akshare 版本: {ak.__version__}")
    lines.append(f"> 测试 API 数量: {len(results)}")
    lines.append("")

    # ── 概览表 ──
    lines.append("## 一、API 概览")
    lines.append("")
    lines.append("| # | API 名称 | 说明 | 状态 | 数据量 | 耗时 |")
    lines.append("|---|---------|------|------|--------|------|")
    for i, r in enumerate(results, 1):
        rows_str = f"{r['rows']} 行" if r['rows'] > 0 else "-"
        lines.append(f"| {i} | `{r['api_name']}` | {r['description']} | {r['status']} | {rows_str} | {r['elapsed_s']}s |")
    lines.append("")

    # ── 详细报告 ──
    lines.append("## 二、详细测试结果")
    lines.append("")
    for i, r in enumerate(results, 1):
        lines.append(f"### {i}. `{r['api_name']}` — {r['description']}")
        lines.append("")
        if r["params"]:
            lines.append(f"**调用参数:** `{r['params']}`")
            lines.append("")
        lines.append(f"- **状态:** {r['status']}")
        lines.append(f"- **数据量:** {r['rows']} 行 × {r['cols']} 列")
        lines.append(f"- **耗时:** {r['elapsed_s']}s")
        if r["columns"]:
            lines.append(f"- **字段列表:** {', '.join(f'`{c}`' for c in r['columns'])}")
            lines.append("")
            lines.append("**字段详情:**")
            lines.append("")
            lines.append("| 字段名 | 数据类型 |")
            lines.append("|--------|----------|")
            for col, dtype in r["dtypes"].items():
                lines.append(f"| `{col}` | {dtype} |")
        if r["notes"]:
            lines.append(f"- **备注:** {r['notes']}")
        if r["sample"]:
            lines.append("")
            lines.append("**样例数据（前 5 行）:**")
            lines.append("")
            lines.append("```json")
            # 转换 datetime 等不可序列化的类型
            sample_clean = []
            for row in r["sample"]:
                clean_row = {}
                for k, v in row.items():
                    if isinstance(v, (pd.Timestamp, datetime)):
                        clean_row[k] = str(v)
                    elif isinstance(v, float) and pd.isna(v):
                        clean_row[k] = None
                    else:
                        clean_row[k] = v
                sample_clean.append(clean_row)
            lines.append(json.dumps(sample_clean, ensure_ascii=False, indent=2, default=str))
            lines.append("```")
        lines.append("")

    # ── 用途评估 ──
    lines.append("## 三、对 Loom 项目的用途评估")
    lines.append("")
    lines.append("### 3.1 概念板块数据")
    lines.append("")
    lines.append("- **stock_board_concept_name_em**: 提供 A 股全部概念板块列表（含板块代码、涨跌幅、换手率等），")
    lines.append("  可用于构建概念板块全景图，追踪热点概念轮动。")
    lines.append("- **stock_board_concept_cons_em**: 获取指定概念板块的成分股列表，")
    lines.append("  可用于在 Loom 中建立「概念 → 个股」的映射关系，辅助产业链穿透分析。")
    lines.append("- **stock_board_concept_hist_em**: 概念板块的历史 K 线数据，")
    lines.append("  可用于回测概念板块轮动策略、计算板块动量因子。")
    lines.append("")
    lines.append("### 3.2 行业板块数据")
    lines.append("")
    lines.append("- **stock_board_industry_name_em**: 东方财富行业板块分类体系，")
    lines.append("  是 Loom 系统中行业分类的基础数据源。")
    lines.append("- **stock_board_industry_cons_em**: 行业板块成分股，")
    lines.append("  可用于构建「行业 → 个股」映射，支持行业轮动分析。")
    lines.append("- **stock_board_industry_hist_em**: 行业板块历史行情，")
    lines.append("  支持行业轮动策略回测。")
    lines.append("")
    lines.append("### 3.3 产业链穿透")
    lines.append("")
    lines.append("- akshare 中没有专门的「产业链」API，但概念板块中包含大量产业链相关概念（如「新能源汽车产业链」、「光伏产业链」等），")
    lines.append("  可通过概念板块 + 成分股的方式实现产业链穿透。")
    lines.append("- 建议在 Loom 中维护一个「产业链概念映射表」，将概念板块与产业链上中下游关联。")
    lines.append("")
    lines.append("### 3.4 资金流向")
    lines.append("")
    lines.append("- 概念板块/行业板块资金流向数据可用于判断市场资金偏好，")
    lines.append("  作为 Loom 中「市场情绪」模块的输入信号。")
    lines.append("")
    lines.append("### 3.5 更新频率建议")
    lines.append("")
    lines.append("| 数据类型 | 建议更新频率 | 说明 |")
    lines.append("|---------|------------|------|")
    lines.append("| 概念/行业板块列表 | 每日 | 板块列表偶尔会新增 |")
    lines.append("| 板块成分股 | 每日 | 成分股可能调整 |")
    lines.append("| 板块历史行情 | 每日收盘后 | 用于回测和因子计算 |")
    lines.append("| 资金流向 | 盘中/每日 | 盘中可实时跟踪 |")
    lines.append("")
    lines.append("### 3.6 与 Loom 架构的集成建议")
    lines.append("")
    lines.append("1. **数据层**: 将板块列表、成分股映射存入 SQLite，建立索引")
    lines.append("2. **分析层**: 基于板块行情数据计算板块动量、轮动因子")
    lines.append("3. **信号层**: 结合资金流向数据生成板块信号")
    lines.append("4. **展示层**: 在 Scout agent 中提供板块穿透查询能力")
    lines.append("")

    # ── 函数清单 ──
    board_funcs = [r for r in results if r["api_name"] == "stock_board_函数列表"]
    if board_funcs:
        lines.append("## 四、akshare 中所有 stock_board 相关函数")
        lines.append("")
        notes = board_funcs[0]["notes"]
        if notes:
            funcs_str = notes.split(": ", 1)[-1] if ": " in notes else notes
            for f in funcs_str.split(", "):
                lines.append(f"- `{f}`")
        lines.append("")

    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"\n✅ 调研报告已保存到: {report_path}")


# ══════════════════════════════════════════════════════════════
# Main
# ══════════════════════════════════════════════════════════════
if __name__ == "__main__":
    print(f"akshare 版本: {ak.__version__}")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # 1. 概念板块列表
    df_concept = test_concept_name()
    time.sleep(2)

    # 2. 概念板块成分股
    df_concept_cons = test_concept_cons("人工智能")
    time.sleep(2)

    # 3. 行业板块列表
    df_industry = test_industry_name()
    time.sleep(2)

    # 4. 行业板块成分股
    df_industry_cons = test_industry_cons("半导体")
    time.sleep(2)

    # 5. 概念板块历史行情
    df_concept_hist = test_concept_hist("人工智能")
    time.sleep(2)

    # 6. 行业板块历史行情
    df_industry_hist = test_industry_hist("半导体")
    time.sleep(2)

    # 7. 产业链相关探索
    test_industry_chain()
    time.sleep(2)

    # 8. 资金流向
    test_concept_fund_flow()

    # ── 总结 ──
    print("\n" + "=" * 90)
    print("总结")
    print("=" * 90)
    for r in results:
        rows_str = f"{r['rows']} 行" if r['rows'] > 0 else "-"
        print(f"  {r['api_name']}: {r['status']} | {rows_str} | {r['elapsed_s']}s")

    # 生成报告
    generate_report()
