# RSS 数据源调研报告

> 调研时间：2026-05-11 | 测试环境：Windows 10 / Python 3.x / feedparser 6.0.12

---

## 一、测试总览

| 类别 | 测试数 | 成功 | 失败 | 成功率 |
|------|--------|------|------|--------|
| 政策类 | 8 | 0 | 8 | 0% |
| 海外财经 | 12 | 9 | 3 | 75% |
| 行业垂直 | 13 | 8 | 5 | 62% |
| **合计** | **33** | **17** | **16** | **52%** |

---

## 二、政策文件数据源

### 2.1 RSS 方式（测试结果：全部不可用）

中国政府部委网站的 RSS 源在海外/非国内网络环境下几乎全部不可用。

| 源 | URL | 错误类型 | 备注 |
|---|---|---|---|
| 中国政府网 | `https://www.gov.cn/rss/govall.xml` | SSL 断连 | gov.cn 所有 RSS 均 SSL 错误 |
| 中国政府网-最新政策 | `https://www.gov.cn/rss/zhengce.xml` | SSL 断连 | 同上 |
| 国务院公报 | `https://www.gov.cn/rss/gongbao.xml` | SSL 断连 | 同上 |
| 财政部 | `http://www.mof.gov.cn/rss/xinwenlianbo.xml` | XML 格式错误 | mismatched tag |
| 工信部 | `https://www.miit.gov.cn/rss/zcwj.xml` | SSL 断连 | 超时 33s |
| 商务部 | `http://www.mofcom.gov.cn/rss/xwfb.xml` | XML 格式错误 | HTML 而非 XML |
| 发改委 | `https://www.ndrc.gov.cn/rss/xxgk.xml` | XML 格式错误 | 内容为 HTML 页面 |
| 证监会 | `http://www.csrc.gov.cn/rss/xwfb.xml` | XML 格式错误 | 内容为 HTML 页面 |

### 2.2 替代获取方案

由于政府 RSS 不可用，建议采用以下替代方案：

| 方案 | 说明 | 推荐度 |
|------|------|--------|
| **Web Scraping** | 爬取 gov.cn 等网站列表页，用 BeautifulSoup 解析 | ⭐⭐⭐⭐⭐ |
| **政府数据开放平台** | `https://data.gov.cn` 有 API 接口 | ⭐⭐⭐⭐ |
| **新华社 RSS** | `http://www.xinhuanet.com/politics/xhll.xml` 等 | ⭐⭐⭐（需验证） |
| **澎湃新闻** | `https://www.thepaper.cn/rss_newsDetail_wap.jsp` | ⭐⭐⭐（政经类新闻聚合） |
| **第三方聚合** | RSSHub 自建实例可生成 gov.cn 等网站的 RSS | ⭐⭐⭐⭐ |

**关键结论**：政策文件获取必须走**爬虫 + 定时任务**方案，RSS 不可行。

---

## 三、海外财经数据源

### 3.1 可用源（9 个）

| 源 | URL | 条目数 | 响应时间 | 更新频率 | 内容质量 |
|---|---|---|---|---|---|
| **Bloomberg Markets** | `https://feeds.bloomberg.com/markets/news.rss` | 30 | 20.8s | 实时 | ⭐⭐⭐⭐⭐ 专业深度 |
| **Bloomberg Technology** | `https://feeds.bloomberg.com/technology/news.rss` | 23 | 1.0s | 实时 | ⭐⭐⭐⭐⭐ |
| **FT World** | `https://www.ft.com/rss/world` | 25 | 2.4s | 实时 | ⭐⭐⭐⭐⭐ |
| **WSJ Markets** | `https://feeds.a.dj.com/rss/RSSMarketsMain.xml` | 20 | 5.3s | 实时 | ⭐⭐⭐⭐⭐ |
| **WSJ World** | `https://feeds.a.dj.com/rss/RSSWorldNews.xml` | 20 | 1.0s | 实时 | ⭐⭐⭐⭐⭐ |
| **CNBC Top News** | `https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=100003114` | 30 | 0.8s | 实时 | ⭐⭐⭐⭐ |
| **Yahoo Finance** | `https://finance.yahoo.com/news/rssindex` | 47 | 1.5s | 实时 | ⭐⭐⭐ |
| **MarketWatch** | `https://feeds.marketwatch.com/marketwatch/topstories` | 10 | 21.1s | 实时 | ⭐⭐⭐⭐ |
| **The Economist Finance** | `https://www.economist.com/finance-and-economics/rss.xml` | 300 | 1.3s | 周更 | ⭐⭐⭐⭐⭐ 深度分析 |

### 3.2 不可用源

| 源 | URL | 错误 | 备注 |
|---|---|---|---|
| Reuters World | `https://feeds.reuters.com/Reuters/worldNews` | SSL 断连 | Reuters RSS 已于 2023 年关闭 |
| Reuters Business | `https://feeds.reuters.com/reuters/businessNews` | SSL 断连 | 同上 |
| Reuters Markets | `https://feeds.reuters.com/reuters/marketsNews` | SSL 断连 | 同上 |

### 3.3 海外财经源推荐优先级

1. **Bloomberg** (Markets + Tech) — 最专业，延迟约 20s 可接受
2. **WSJ** (Markets + World) — 速度快，权威性高
3. **The Economist** — 条目量大（300），适合深度分析场景
4. **CNBC** — 响应最快（0.8s），适合实时监控
5. **Yahoo Finance** — 条目最多（47），覆盖广但质量参差
6. **MarketWatch** — 响应慢（21s），作为备用
7. **FT World** — 高质量但部分内容需付费订阅

---

## 四、行业垂直媒体 RSS

### 4.1 可用源（8 个）

| 源 | URL | 条目数 | 响应时间 | 内容质量 |
|---|---|---|---|---|
| **钛媒体** | `https://www.tmtpost.com/rss.xml` | 18 | 8.3s | ⭐⭐⭐⭐ 深度科技商业 |
| **IT之家** | `https://www.ithome.com/rss/` | 60 | 3.0s | ⭐⭐⭐ 消费科技，量大 |
| **雷锋网** | `https://www.leiphone.com/feed` | 20 | 18.1s | ⭐⭐⭐⭐ AI/机器人 |
| **爱范儿** | `https://www.ifanr.com/feed` | 20 | 4.0s | ⭐⭐⭐ 消费科技 |
| **TechCrunch** | `https://techcrunch.com/feed/` | 20 | 0.6s | ⭐⭐⭐⭐⭐ 全球科技创投 |
| **Hacker News Best** | `https://hnrss.org/best` | 30 | 1.6s | ⭐⭐⭐⭐ 技术社区热点 |
| **ArsTechnica** | `https://feeds.arstechnica.com/arstechnica/index` | 20 | 0.9s | ⭐⭐⭐⭐⭐ 深度科技 |
| **The Verge** | `https://www.theverge.com/rss/index.xml` | 10 | 1.2s | ⭐⭐⭐⭐ 消费科技 |

### 4.2 不可用源

| 源 | URL | 错误 | 替代方案 |
|---|---|---|---|
| 36氪 | `https://36kr.com/feed` | SSL 断连 | RSSHub: `https://rsshub.app/36kr/newsflashes` |
| 虎嗅 | `https://www.huxiu.com/rss/0.xml` | XML 格式错误 | RSSHub: `https://rsshub.app/huxiu/article` |
| 机器之心 | `https://www.jiqizhixin.com/rss` | XML 格式错误 | RSSHub |
| 半导体行业观察 | `https://www.semiinsights.com/rss` | SSL 断连 | 爬虫方案 |
| 集微网 | `https://www.jiweixin.com/rss` | SSL 断连 | 爬虫方案 |

### 4.3 半导体行业特别说明

半导体行业 RSS 源全部不可用，建议：
- **RSSHub 自建**：`https://rsshub.app/semiinsights` 等路由
- **SEMI 官网**：`https://www.semi.org/en/resources/rss-feeds`（英文）
- **AnandTech / Tom's Hardware** 等海外半导体媒体 RSS
- **爬虫直接抓取** semiinsights.com / jiweixin.com 列表页

---

## 五、国内 RSS 源共性问题

从测试结果来看，国内 RSS 源存在以下共性问题：

1. **SSL/TLS 不兼容**：大量 `.gov.cn` 和部分国内站点在非国内网络环境下 SSL 握手失败
2. **XML 格式不规范**：返回 HTML 而非 XML（"mismatched tag"），RSS 标准合规性差
3. **维护状态差**：许多站点的 RSS 功能是历史遗留，已不再积极维护
4. **需要国内网络环境**：测试在当前网络环境下进行，国内网络环境结果可能不同

---

## 六、架构建议

基于调研结果，Scout Agent 的数据获取架构建议：

```
┌─────────────────────────────────────────────────┐
│                 Scout Agent                       │
├──────────┬──────────┬──────────┬────────────────┤
│ RSS 层    │ 爬虫层    │ API 层    │ RSSHub 层      │
├──────────┼──────────┼──────────┼────────────────┤
│ Bloomberg │ gov.cn   │ data.gov │ 36氪/虎嗅      │
│ WSJ       │ mof.cn   │ .cn      │ 半导体行业观察   │
│ CNBC      │ miit.cn  │          │ 机器之心       │
│ FT        │ 证监会   │          │                │
│ Economist │ 发改委   │          │                │
│ TechCrunch│          │          │                │
│ HN/ArsTV │          │          │                │
│ 钛媒体    │          │          │                │
│ IT之家    │          │          │                │
│ 雷锋网    │          │          │                │
│ 爱范儿    │          │          │                │
└──────────┴──────────┴──────────┴────────────────┘
```

### 优先级建议

| 优先级 | 数据类别 | 方案 | 频率 |
|--------|----------|------|------|
| P0 | 海外财经（Bloomberg/WSJ/CNBC） | RSS 直接拉取 | 5-15 分钟 |
| P0 | 国内政策（gov.cn 各部委） | 爬虫 + 解析 | 1-2 小时 |
| P1 | 行业媒体（钛媒体/IT之家等） | RSS 直接拉取 | 30 分钟 |
| P1 | 行业媒体（36氪/虎嗅等） | RSSHub 或爬虫 | 30 分钟 |
| P2 | 深度分析（Economist/FT） | RSS 直接拉取 | 每日 |

---

## 七、测试产出文件

| 文件 | 路径 | 说明 |
|------|------|------|
| 测试脚本 | `scripts/test_rss_sources.py` | 34 个源的自动化测试 |
| 测试结果 JSON | `data/rss_test_results.json` | 机器可读的测试结果 |
| 调研报告 | `docs/rss_sources_research.md` | 本文档 |

---

*报告生成时间：2026-05-11 15:45*
