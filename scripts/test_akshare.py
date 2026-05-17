"""
akshare API 调研测试脚本
测试以下 API：
1. stock_news_em — 获取个股新闻（东方财富）
2. stock_individual_notice_report — 获取个股公告（东方财富）
3. stock_financial_abstract — 获取财务摘要（新浪财经）

测试股票：600519（贵州茅台）
akshare 版本：1.18.60
"""

import akshare as ak
import pandas as pd
import time

pd.set_option("display.max_columns", None)
pd.set_option("display.max_colwidth", 60)
pd.set_option("display.width", 200)

SYMBOL = "600519"


def test_stock_news_em():
    """测试 stock_news_em — 个股新闻"""
    print("=" * 80)
    print("1. stock_news_em — 获取个股新闻（东方财富）")
    print("=" * 80)
    print(f"调用: ak.stock_news_em(symbol='{SYMBOL}')")
    print("参数: symbol (str) — 股票代码，默认 '603777'")
    print("返回: 最近 100 条新闻（实际测试返回 10 条）")
    try:
        start = time.time()
        df = ak.stock_news_em(symbol=SYMBOL)
        elapsed = time.time() - start
        print(f"耗时: {elapsed:.2f}s")
        print(f"数据量: {len(df)} 行 x {len(df.columns)} 列")
        print(f"列名: {list(df.columns)}")
        print(f"数据类型:")
        for col in df.columns:
            print(f"  {col}: {df[col].dtype}")
        print(f"\n前 3 条数据:")
        for i, row in df.head(3).iterrows():
            print(f"  [{i}] {row['新闻标题']}")
            print(f"      来源: {row['文章来源']} | 时间: {row['发布时间']}")
        return df
    except Exception as e:
        print(f"调用失败: {e}")
        return None


def test_stock_individual_notice_report():
    """测试 stock_individual_notice_report — 个股公告"""
    print("\n" + "=" * 80)
    print("2. stock_individual_notice_report — 获取个股公告（东方财富）")
    print("=" * 80)
    print(f"调用: ak.stock_individual_notice_report(security='{SYMBOL}', symbol='全部')")
    print("参数:")
    print("  security (str) — 股票代码")
    print("  symbol (str) — 报告类型，默认 '全部'")
    print("    可选: '全部', '重大事项', '财务报告', '融资公告', '风险提示', '资产重组', '信息变更', '持股变动'")
    print("  begin_date (str) — 开始日期，可选")
    print("  end_date (str) — 结束日期，可选")
    print("返回: 个股公告列表")
    try:
        start = time.time()
        df = ak.stock_individual_notice_report(security=SYMBOL, symbol="全部")
        elapsed = time.time() - start
        print(f"耗时: {elapsed:.2f}s")
        print(f"数据量: {len(df)} 行 x {len(df.columns)} 列")
        print(f"列名: {list(df.columns)}")
        print(f"数据类型:")
        for col in df.columns:
            print(f"  {col}: {df[col].dtype}")
        print(f"\n前 3 条数据:")
        for i, row in df.head(3).iterrows():
            print(f"  [{i}] {row['公告标题']}")
            print(f"      类型: {row['公告类型']} | 日期: {row['公告日期']}")
        return df
    except Exception as e:
        print(f"调用失败: {e}")
        return None


def test_stock_financial_abstract():
    """测试 stock_financial_abstract — 财务摘要"""
    print("\n" + "=" * 80)
    print("3. stock_financial_abstract — 获取财务摘要（新浪财经）")
    print("=" * 80)
    print(f"调用: ak.stock_financial_abstract(symbol='{SYMBOL}')")
    print("参数: symbol (str) — 股票代码，默认 '600004'")
    print("返回: 财务报表关键指标（行=指标，列=报告期）")
    try:
        start = time.time()
        df = ak.stock_financial_abstract(symbol=SYMBOL)
        elapsed = time.time() - start
        print(f"耗时: {elapsed:.2f}s")
        print(f"数据量: {len(df)} 行 x {len(df.columns)} 列")
        print(f"前两列: 选项, 指标")
        print(f"数据列（报告期）: {len(df.columns) - 2} 个，从 {df.columns[-1]} 到 {df.columns[2]}")

        # 按类别分组展示指标
        print(f"\n指标分类及指标列表:")
        categories = df["选项"].unique()
        for cat in categories:
            items = df[df["选项"] == cat]["指标"].tolist()
            print(f"  {cat}: {', '.join(items)}")

        # 展示最近一期部分数据
        latest_col = df.columns[2]  # 最近的报告期
        print(f"\n最近报告期 ({latest_col}) 关键数据:")
        for _, row in df.head(8).iterrows():
            val = row[latest_col]
            if pd.notna(val):
                print(f"  {row['指标']}: {val:,.0f}")
            else:
                print(f"  {row['指标']}: N/A")
        return df
    except Exception as e:
        print(f"调用失败: {e}")
        return None


if __name__ == "__main__":
    print(f"akshare 版本: {ak.__version__}")
    print(f"测试股票: {SYMBOL} (贵州茅台)")
    print()

    df1 = test_stock_news_em()
    time.sleep(2)  # 避免请求过快

    df2 = test_stock_individual_notice_report()
    time.sleep(2)

    df3 = test_stock_financial_abstract()

    print("\n" + "=" * 80)
    print("总结")
    print("=" * 80)
    apis = [
        ("stock_news_em", df1, "个股新闻"),
        ("stock_individual_notice_report", df2, "个股公告"),
        ("stock_financial_abstract", df3, "财务摘要"),
    ]
    for name, df, desc in apis:
        if df is not None and len(df) > 0:
            print(f"  {name} ({desc}): ✅ 成功 — {len(df)} 行, {len(df.columns)} 列")
        else:
            print(f"  {name} ({desc}): ❌ 失败或无数据")
