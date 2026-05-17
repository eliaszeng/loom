"""Scout Agent 真实数据测试 — 拉取 A 股新闻并抽取事实。"""

import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from loom.config import Settings
from loom.log import setup_logger
from loom.agents.scout import ScoutAgent, ScoutInput
from loom.data.models import RawEvent, SourceType


# 测试股票列表
TEST_STOCKS = [
    {"code": "600519", "name": "贵州茅台"},
    {"code": "000858", "name": "五粮液"},
    {"code": "300750", "name": "宁德时代"},
]


def fetch_news(stock_code: str, stock_name: str) -> list[dict]:
    """用 akshare 拉取个股新闻。"""
    import akshare as ak

    print(f"\n{'='*60}")
    print(f"拉取 {stock_name}({stock_code}) 的新闻...")
    print(f"{'='*60}")

    try:
        df = ak.stock_news_em(symbol=stock_code)
        # 取前 3 条
        news_list = []
        for _, row in df.head(3).iterrows():
            news_list.append({
                "title": str(row.get("新闻标题", "")),
                "content": str(row.get("新闻内容", ""))[:500],
                "url": str(row.get("新闻链接", "")),
                "time": str(row.get("发布时间", "")),
            })
            print(f"  📰 {row.get('新闻标题', 'N/A')}")
        return news_list
    except Exception as e:
        print(f"  ❌ 拉取失败: {e}")
        return []


async def test_scout_on_news(stock_code: str, stock_name: str, news: dict):
    """用 Scout Agent 对单条新闻抽取事实。"""
    settings = Settings()
    setup_logger(level=settings.log_level, log_file=settings.log_file, trace_enabled=settings.trace_enabled)
    agent = ScoutAgent(settings)

    # 构造 RawEvent
    event = RawEvent(
        event_id=f"test_{stock_code}_{hash(news['title']) % 10000:04d}",
        source_type=SourceType.NEWS,
        source_url=news["url"],
        source_credibility=0.7,
        raw_content=f"{news['title']}\n\n{news['content']}",
        raw_title=news["title"],
    )

    scout_input = ScoutInput(
        event=event,
        relevant_entities=[stock_name],
    )

    print(f"\n🔍 Scout 抽取: {news['title'][:50]}...")
    try:
        result = await agent.process(scout_input)
        print(f"  ✅ 抽取到 {len(result.facts)} 条事实")
        for i, fact in enumerate(result.facts, 1):
            print(f"  事实{i}: {fact.subject} → {fact.predicate} → {fact.object}")
            print(f"    置信度: {fact.confidence:.2f}")
            if fact.raw_quote:
                print(f"    原文: {fact.raw_quote[:80]}...")
        return result
    except Exception as e:
        print(f"  ❌ 抽取失败: {e}")
        return None


async def main():
    """主测试流程。"""
    print("=" * 60)
    print("Loom Scout Agent 真实数据测试")
    print("=" * 60)

    all_results = []

    for stock in TEST_STOCKS:
        news_list = fetch_news(stock["code"], stock["name"])
        if not news_list:
            continue

        # 只取第一条新闻测试
        result = await test_scout_on_news(
            stock["code"], stock["name"], news_list[0]
        )
        if result:
            all_results.append({
                "stock": stock["name"],
                "news_title": news_list[0]["title"],
                "facts_count": len(result.facts),
                "facts": [
                    {
                        "subject": f.subject,
                        "predicate": f.predicate,
                        "object": f.object,
                        "confidence": f.confidence,
                    }
                    for f in result.facts
                ],
            })

    # 汇总
    print(f"\n{'='*60}")
    print("汇总结果")
    print(f"{'='*60}")
    print(f"测试股票: {len(TEST_STOCKS)} 只")
    print(f"成功抽取: {len(all_results)} 条新闻")
    print(f"总事实数: {sum(r['facts_count'] for r in all_results)}")

    # 保存结果
    output_file = Path(__file__).resolve().parent.parent / "docs" / "scout_test_results.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)
    print(f"\n结果已保存到: {output_file}")


if __name__ == "__main__":
    asyncio.run(main())
