#!/usr/bin/env python3
"""
RSS 数据源可用性测试脚本
测试政策文件、海外财经、行业垂直媒体 RSS 源的可访问性和解析质量。
"""

import time
import json
from datetime import datetime, timezone
from dataclasses import dataclass, asdict
from typing import Optional

import feedparser


@dataclass
class RSSSource:
    """RSS 数据源定义"""
    name: str
    url: str
    category: str  # policy / overseas_finance / industry
    language: str  # zh / en
    description: str = ""
    update_frequency: str = ""


@dataclass
class TestResult:
    """测试结果"""
    source: RSSSource
    status: str = "pending"  # success / failed / timeout / no_entries
    error: Optional[str] = None
    entry_count: int = 0
    feed_title: str = ""
    feed_link: str = ""
    feed_updated: str = ""
    sample_entries: list = None
    response_time_ms: float = 0
    content_quality: str = ""  # high / medium / low

    def __post_init__(self):
        if self.sample_entries is None:
            self.sample_entries = []


# ── 数据源定义 ──────────────────────────────────────────────────────────────

# 1. 国务院/部委官网政策文件
POLICY_SOURCES = [
    RSSSource(
        name="中国政府网 - 国务院政策",
        url="http://www.gov.cn/rss/govall.xml",
        category="policy",
        language="zh",
        description="国务院最新政策文件、会议、人事任免",
        update_frequency="每日多条",
    ),
    RSSSource(
        name="中国政府网 - 最新政策",
        url="http://www.gov.cn/rss/zhengce.xml",
        category="policy",
        language="zh",
        description="最新政策文件",
        update_frequency="每日",
    ),
    RSSSource(
        name="中国政府网 - 国务院公报",
        url="http://www.gov.cn/rss/gongbao.xml",
        category="policy",
        language="zh",
        description="国务院公报全文",
        update_frequency="不定期",
    ),
    RSSSource(
        name="中国政府网 - 新闻发布",
        url="http://www.gov.cn/rss/xinwenfb.xml",
        category="policy",
        language="zh",
        description="国新办新闻发布会",
        update_frequency="每周数次",
    ),
    RSSSource(
        name="财政部 - 新闻联播",
        url="http://www.mof.gov.cn/rss/xinwenlianbo.xml",
        category="policy",
        language="zh",
        description="财政部新闻",
        update_frequency="每周数次",
    ),
    RSSSource(
        name="商务部 - 新闻发布",
        url="http://www.mofcom.gov.cn/rss/xwfb.xml",
        category="policy",
        language="zh",
        description="商务部新闻发布",
        update_frequency="每日",
    ),
    RSSSource(
        name="证监会 - 新闻发布",
        url="http://www.csrc.gov.cn/csrc/c100028/common_list.shtml",
        category="policy",
        language="zh",
        description="证监会新闻发布（注：该网站无 RSS，需爬虫）",
        update_frequency="每日",
    ),
    RSSSource(
        name="央行 - 新闻发布",
        url="http://www.pbc.gov.cn/rss/xinwenfabu.xml",
        category="policy",
        language="zh",
        description="中国人民银行新闻发布",
        update_frequency="每周数次",
    ),
    RSSSource(
        name="工信部 - 新闻发布",
        url="https://www.miit.gov.cn/rss/xwfb.xml",
        category="policy",
        language="zh",
        description="工信部新闻发布",
        update_frequency="每日",
    ),
    RSSSource(
        name="发改委 - 新闻发布",
        url="https://www.ndrc.gov.cn/rss/xwfb.xml",
        category="policy",
        language="zh",
        description="国家发改委新闻",
        update_frequency="每日",
    ),
]

# 2. 海外财经 RSS 源
OVERSEAS_FINANCE_SOURCES = [
    RSSSource(
        name="Reuters - World News",
        url="https://feeds.reuters.com/Reuters/worldNews",
        category="overseas_finance",
        language="en",
        description="路透社世界新闻",
        update_frequency="实时",
    ),
    RSSSource(
        name="Reuters - Business News",
        url="https://feeds.reuters.com/reuters/businessNews",
        category="overseas_finance",
        language="en",
        description="路透社商业新闻",
        update_frequency="实时",
    ),
    RSSSource(
        name="Reuters - Markets",
        url="https://feeds.reuters.com/reuters/marketsNews",
        category="overseas_finance",
        language="en",
        description="路透社市场新闻",
        update_frequency="实时",
    ),
    RSSSource(
        name="Bloomberg - Markets",
        url="https://feeds.bloomberg.com/markets/news.rss",
        category="overseas_finance",
        language="en",
        description="彭博市场新闻",
        update_frequency="实时",
    ),
    RSSSource(
        name="Bloomberg - Technology",
        url="https://feeds.bloomberg.com/technology/news.rss",
        category="overseas_finance",
        language="en",
        description="彭博科技新闻",
        update_frequency="实时",
    ),
    RSSSource(
        name="Bloomberg - Politics",
        url="https://feeds.bloomberg.com/politics/news.rss",
        category="overseas_finance",
        language="en",
        description="彭博政治新闻",
        update_frequency="实时",
    ),
    RSSSource(
        name="Financial Times - World",
        url="https://www.ft.com/rss/world",
        category="overseas_finance",
        language="en",
        description="金融时报世界新闻",
        update_frequency="实时",
    ),
    RSSSource(
        name="Financial Times - Companies",
        url="https://www.ft.com/rss/companies",
        category="overseas_finance",
        language="en",
        description="金融时报公司新闻",
        update_frequency="实时",
    ),
    RSSSource(
        name="Wall Street Journal - World",
        url="https://feeds.a.dj.com/rss/RSSWorldNews.xml",
        category="overseas_finance",
        language="en",
        description="华尔街日报世界新闻",
        update_frequency="实时",
    ),
    RSSSource(
        name="Wall Street Journal - Markets",
        url="https://feeds.a.dj.com/rss/RSSMarketsMain.xml",
        category="overseas_finance",
        language="en",
        description="华尔街日报市场新闻",
        update_frequency="实时",
    ),
    RSSSource(
        name="CNBC - Top News",
        url="https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=100003114",
        category="overseas_finance",
        language="en",
        description="CNBC 头条新闻",
        update_frequency="实时",
    ),
    RSSSource(
        name="CNBC - World",
        url="https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=100727362",
        category="overseas_finance",
        language="en",
        description="CNBC 世界新闻",
        update_frequency="实时",
    ),
    RSSSource(
        name="Yahoo Finance - Top Stories",
        url="https://finance.yahoo.com/news/rssindex",
        category="overseas_finance",
        language="en",
        description="雅虎财经头条",
        update_frequency="实时",
    ),
    RSSSource(
        name="MarketWatch - Top Stories",
        url="https://feeds.marketwatch.com/marketwatch/topstories",
        category="overseas_finance",
        language="en",
        description="MarketWatch 头条",
        update_frequency="实时",
    ),
    RSSSource(
        name="The Economist - Finance",
        url="https://www.economist.com/finance-and-economics/rss.xml",
        category="overseas_finance",
        language="en",
        description="经济学人 - 财经",
        update_frequency="每周",
    ),
    RSSSource(
        name="The Economist - Business",
        url="https://www.economist.com/business/rss.xml",
        category="overseas_finance",
        language="en",
        description="经济学人 - 商业",
        update_frequency="每周",
    ),
    RSSSource(
        name="Federal Reserve - Press Releases",
        url="https://www.federalreserve.gov/feeds/press_all.xml",
        category="overseas_finance",
        language="en",
        description="美联储新闻稿",
        update_frequency="不定期",
    ),
    RSSSource(
        name="ECB - Press Releases",
        url="https://www.ecb.europa.eu/rss/press.html",
        category="overseas_finance",
        language="en",
        description="欧洲央行新闻稿",
        update_frequency="不定期",
    ),
]

# 3. 行业垂直媒体 RSS
INDUSTRY_SOURCES = [
    RSSSource(
        name="36氪",
        url="https://36kr.com/feed",
        category="industry",
        language="zh",
        description="36氪 - 创投、科技、商业",
        update_frequency="每日多条",
    ),
    RSSSource(
        name="虎嗅",
        url="https://www.huxiu.com/rss/0.xml",
        category="industry",
        language="zh",
        description="虎嗅 - 科技商业深度",
        update_frequency="每日多条",
    ),
    RSSSource(
        name="钛媒体",
        url="https://www.tmtpost.com/rss.xml",
        category="industry",
        language="zh",
        description="钛媒体 - 科技财经",
        update_frequency="每日多条",
    ),
    RSSSource(
        name="半导体行业观察",
        url="https://www.semiinsights.com/rss",
        category="industry",
        language="zh",
        description="半导体行业观察 - 芯片行业深度分析",
        update_frequency="每日",
    ),
    RSSSource(
        name="集微网",
        url="https://www.jiweixin.com/rss",
        category="industry",
        language="zh",
        description="集微网 - 半导体产业",
        update_frequency="每日多条",
    ),
    RSSSource(
        name="IT之家",
        url="https://www.ithome.com/rss/",
        category="industry",
        language="zh",
        description="IT之家 - 科技资讯",
        update_frequency="实时",
    ),
    RSSSource(
        name="机器之心",
        url="https://www.jiqizhixin.com/rss",
        category="industry",
        language="zh",
        description="机器之心 - AI/机器学习",
        update_frequency="每日",
    ),
    RSSSource(
        name="TechCrunch",
        url="https://techcrunch.com/feed/",
        category="industry",
        language="en",
        description="TechCrunch - 全球科技创投",
        update_frequency="实时",
    ),
    RSSSource(
        name="The Verge",
        url="https://www.theverge.com/rss/index.xml",
        category="industry",
        language="en",
        description="The Verge - 科技消费电子",
        update_frequency="实时",
    ),
    RSSSource(
        name="Ars Technica",
        url="https://feeds.arstechnica.com/arstechnica/index",
        category="industry",
        language="en",
        description="Ars Technica - 深度科技报道",
        update_frequency="每日数条",
    ),
    RSSSource(
        name="Wired",
        url="https://www.wired.com/feed/rss",
        category="industry",
        language="en",
        description="Wired - 科技文化",
        update_frequency="每日数条",
    ),
    RSSSource(
        name="Hacker News - Best",
        url="https://hnrss.org/best",
        category="industry",
        language="en",
        description="Hacker News 最佳帖子",
        update_frequency="实时",
    ),
    RSSSource(
        name="Hacker News - New",
        url="https://hnrss.org/newest",
        category="industry",
        language="en",
        description="Hacker News 最新帖子",
        update_frequency="实时",
    ),
]


def test_rss_source(source: RSSSource, timeout: int = 15) -> TestResult:
    """测试单个 RSS 源"""
    result = TestResult(source=source)
    start = time.time()

    try:
        feed = feedparser.parse(
            source.url,
            agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        )
        elapsed = (time.time() - start) * 1000
        result.response_time_ms = round(elapsed, 1)

        # 检查解析错误
        if feed.bozo and not feed.entries:
            result.status = "failed"
            result.error = str(feed.bozo_exception)
            return result

        if not feed.entries:
            result.status = "no_entries"
            result.error = "RSS 解析成功但无条目"
            return result

        result.status = "success"
        result.entry_count = len(feed.entries)
        result.feed_title = feed.feed.get("title", "")
        result.feed_link = feed.feed.get("link", "")

        # 获取更新时间
        if hasattr(feed, "updated"):
            result.feed_updated = feed.updated
        elif feed.entries and hasattr(feed.entries[0], "published"):
            result.feed_updated = feed.entries[0].get("published", "")

        # 采样前 3 条
        for entry in feed.entries[:3]:
            result.sample_entries.append({
                "title": entry.get("title", "")[:100],
                "link": entry.get("link", ""),
                "published": entry.get("published", entry.get("updated", "")),
                "summary": entry.get("summary", "")[:200],
            })

        # 评估内容质量
        has_content = any(e.get("summary") for e in feed.entries[:5])
        has_links = all(e.get("link") for e in feed.entries[:3])
        if result.entry_count >= 10 and has_content and has_links:
            result.content_quality = "high"
        elif result.entry_count >= 3 and has_links:
            result.content_quality = "medium"
        else:
            result.content_quality = "low"

    except Exception as e:
        elapsed = (time.time() - start) * 1000
        result.response_time_ms = round(elapsed, 1)
        result.status = "failed"
        result.error = f"{type(e).__name__}: {e}"

    return result


def print_header(title: str):
    """打印分隔标题"""
    print(f"\n{'=' * 80}")
    print(f"  {title}")
    print(f"{'=' * 80}")


def print_result(result: TestResult):
    """打印单条测试结果"""
    status_icon = {
        "success": "✅",
        "failed": "❌",
        "no_entries": "⚠️",
        "pending": "⏳",
    }.get(result.status, "❓")

    quality_icon = {
        "high": "🟢",
        "medium": "🟡",
        "low": "🔴",
    }.get(result.content_quality, "⚪")

    print(f"\n  {status_icon} {result.source.name}")
    print(f"     URL: {result.source.url}")
    print(f"     分类: {result.source.category} | 语言: {result.source.language}")
    if result.source.description:
        print(f"     描述: {result.source.description}")

    if result.status == "success":
        print(f"     状态: 成功 | 条目: {result.entry_count} | "
              f"响应: {result.response_time_ms}ms | 质量: {quality_icon} {result.content_quality}")
        if result.feed_title:
            print(f"     Feed标题: {result.feed_title}")
        if result.sample_entries:
            print(f"     最新条目:")
            for i, entry in enumerate(result.sample_entries[:2], 1):
                print(f"       [{i}] {entry['title']}")
                if entry['published']:
                    print(f"           发布: {entry['published']}")
    elif result.status == "failed":
        print(f"     状态: 失败 | 响应: {result.response_time_ms}ms")
        print(f"     错误: {result.error}")
    elif result.status == "no_entries":
        print(f"     状态: 无条目 | 响应: {result.response_time_ms}ms")


def main():
    """主测试流程"""
    print(f"{'#' * 80}")
    print(f"  RSS 数据源可用性测试")
    print(f"  测试时间: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}")
    print(f"  测试环境: Windows 10 / Python / feedparser 6.0.12")
    print(f"{'#' * 80}")

    all_results: list[TestResult] = []

    # ── 测试政策类 ──
    print_header("一、国务院/部委官网政策文件 RSS")
    print("  说明：中国政府网站通常不提供标准 RSS，以下为已知或推测的 RSS 地址")
    print("  备注：如 RSS 不可用，建议采用 web scraping 方案\n")

    for source in POLICY_SOURCES:
        result = test_rss_source(source)
        all_results.append(result)
        print_result(result)

    # ── 测试海外财经类 ──
    print_header("二、海外财经 RSS 源")
    print("  来源：Reuters, Bloomberg, FT, WSJ, CNBC, Yahoo Finance, 等\n")

    for source in OVERSEAS_FINANCE_SOURCES:
        result = test_rss_source(source)
        all_results.append(result)
        print_result(result)

    # ── 测试行业垂直类 ──
    print_header("三、行业垂直媒体 RSS")
    print("  来源：36氪, 虎嗅, 钛媒体, 半导体行业观察, TechCrunch, 等\n")

    for source in INDUSTRY_SOURCES:
        result = test_rss_source(source)
        all_results.append(result)
        print_result(result)

    # ── 汇总统计 ──
    print_header("四、测试汇总")

    success = [r for r in all_results if r.status == "success"]
    failed = [r for r in all_results if r.status == "failed"]
    no_entries = [r for r in all_results if r.status == "no_entries"]

    print(f"\n  总计测试: {len(all_results)} 个源")
    print(f"  ✅ 成功: {len(success)} 个")
    print(f"  ❌ 失败: {len(failed)} 个")
    print(f"  ⚠️  无条目: {len(no_entries)} 个")

    # 按分类统计
    print(f"\n  按分类:")
    for cat in ["policy", "overseas_finance", "industry"]:
        cat_results = [r for r in all_results if r.source.category == cat]
        cat_success = [r for r in cat_results if r.status == "success"]
        cat_names = {
            "policy": "政策文件",
            "overseas_finance": "海外财经",
            "industry": "行业垂直",
        }
        print(f"    {cat_names[cat]}: {len(cat_success)}/{len(cat_results)} 成功")

    # 可用源推荐
    print(f"\n  可用源推荐（按内容质量排序）:")
    high_quality = [r for r in success if r.content_quality == "high"]
    medium_quality = [r for r in success if r.content_quality == "medium"]
    for r in sorted(high_quality + medium_quality,
                    key=lambda x: x.response_time_ms):
        q = "🟢高" if r.content_quality == "high" else "🟡中"
        print(f"    {q} {r.source.name} ({r.entry_count}条, {r.response_time_ms}ms)")

    # ── 导出 JSON 结果 ──
    output = {
        "test_time": datetime.now(timezone.utc).isoformat(),
        "summary": {
            "total": len(all_results),
            "success": len(success),
            "failed": len(failed),
            "no_entries": len(no_entries),
        },
        "results": [
            {
                "name": r.source.name,
                "url": r.source.url,
                "category": r.source.category,
                "language": r.source.language,
                "description": r.source.description,
                "status": r.status,
                "entry_count": r.entry_count,
                "response_time_ms": r.response_time_ms,
                "content_quality": r.content_quality,
                "error": r.error,
                "feed_title": r.feed_title,
                "sample_entries": r.sample_entries[:1],
            }
            for r in all_results
        ],
    }

    json_path = "data/rss_test_results.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    print(f"\n  结果已保存至: {json_path}")

    # ── 政策文件替代方案说明 ──
    print_header("五、政策文件获取替代方案建议")
    print("""
  由于中国政府网站 RSS 支持不稳定，建议采用以下替代方案:

  1. Web Scraping (推荐)
     - 目标: gov.cn, mof.gov.cn, csrc.gov.cn, pbc.gov.cn 等
     - 工具: httpx + BeautifulSoup / lxml
     - 优点: 稳定可靠，可定制解析逻辑
     - 缺点: 需维护选择器，需处理反爬

  2. 政府数据 API
     - 国家统计局 API: data.stats.gov.cn
     - 中国人民银行数据: pbc.gov.cn/diaochatongjisi/
     - 优点: 结构化数据，无需解析 HTML
     - 缺点: 更新不及时，覆盖有限

  3. 第三方聚合
     - RSSHub (自建): 可为几乎任何网站生成 RSS
     - 部署: https://docs.rsshub.app/zh/deploy/
     - 优点: 统一接口，社区维护路由
     - 缺点: 需自建实例，路由可能失效
    """)

    return all_results


if __name__ == "__main__":
    main()
