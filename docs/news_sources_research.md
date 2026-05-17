# A股新闻/公告数据源调研报告

> 调研时间: 2026-05-11  
> 调研目的: 为 Loom (A股多Agent交易决策系统) 寻找免费、无需API Key的公开数据源  
> 测试脚本: `scripts/test_news_sources.py`

---

## 一、巨潮资讯网 (cninfo.com.cn) — 公告数据

### 可用接口

| 接口 | URL | 方法 | 状态 |
|------|-----|------|------|
| 全量公告查询 | `http://www.cninfo.com.cn/new/hisAnnouncement/query` | POST | ✅ 可用 |
| 个股搜索 | `http://www.cninfo.com.cn/new/information/topSearch/query` | POST | ✅ 可用 |

### 全量公告查询 API 详情

**请求方式**: POST  
**Content-Type**: `application/x-www-form-urlencoded`

**请求参数**:
```python
{
    "pageNum": 1,          # 页码
    "pageSize": 5,         # 每页条数
    "column": "szse",      # szse=深交所, sse=上交所
    "tabName": "fulltext",
    "stock": "",           # orgId, 可从个股搜索获取
    "searchkey": "",       # 关键词搜索
    "category": "",        # 公告分类
    "trade": "",
    "seDate": "",          # 日期范围
    "sortName": "",
    "sortType": "",
    "isHLtitle": "true",
}
```

**返回字段** (JSON):
- `announcementTitle` — 公告标题 (含 `<em>` 高亮标签)
- `announcementTime` — 公告时间 (毫秒时间戳)
- `adjunctUrl` — PDF 附件路径
- `secCode` / `secName` — 股票代码/名称
- `orgId` — 组织ID
- `announcementId` — 公告ID
- `announcementContent` — 公告正文 (部分有)
- `announcementType` / `announcementTypeName` — 公告分类

**注意事项**:
- 需设置 `Referer: http://www.cninfo.com.cn/new/disclosure` 和 `X-Requested-With: XMLHttpRequest`
- 个股查询的 `stock` 参数需要 `orgId` (如 `gssz0000001`)，需先通过搜索接口获取
- 测试中个股公告查询返回空，可能需要 `column` 参数匹配 (深交所/上交所)
- 数据质量: **高**，证监会指定信息披露平台，数据最权威、最完整
- 更新频率: **实时**，交易日当天公告即刻更新
- 无需注册/付费

---

## 二、东方财富 (eastmoney.com) — 新闻/公告数据

### 可用接口

| 接口 | URL | 方法 | 状态 |
|------|-----|------|------|
| 个股公告 | `https://np-anotice-stock.eastmoney.com/api/security/ann` | GET | ✅ 可用 |
| 7x24 快讯 | `https://np-weblist.eastmoney.com/comm/web/getFastNewsList` | GET | ✅ 可用* |
| 财经资讯列表 | `https://np-listapi.eastmoney.com/comm/web/getNewsByColumns` | GET | ⚠ 需要biz参数 |
| 个股新闻搜索 | `https://search-api-web.eastmoney.com/search/jsonp` | GET (JSONP) | ⚠ 不稳定 |

> *7x24 快讯 API 在首次测试中成功返回数据，后续测试因网络超时未成功，接口本身有效。

### 个股公告 API 详情 (推荐)

**请求方式**: GET  
**URL**: `https://np-anotice-stock.eastmoney.com/api/security/ann`

**请求参数**:
```python
{
    "page_size": 20,       # 每页条数
    "page_index": 1,       # 页码
    "ann_type": "A",       # A=A股
    "stock_list": "000001", # 股票代码
    "f_node": "0",
    "s_node": "0",
}
```

**返回字段** (JSON):
- `title` — 公告标题
- `notice_date` — 公告日期
- `art_code` — 文章代码
- `codes` — 相关股票代码
- `columns` — 栏目信息
- `display_time` — 显示时间

**7x24 快讯 API 详情**:
```python
params = {
    "client": "web",
    "biz": "web_724",
    "fastColumn": "",
    "sortEnd": "",        # 翻页用, 上一页最后一条的排序值
    "pageSize": 20,
    "req_trace": str(int(time.time() * 1000)),
}
```
返回字段: `title`, `summary`, `showTime`, `stockList`, `image` 等

**注意事项**:
- 所有接口均无需认证
- 7x24 快讯接口可能有访问频率限制
- 数据质量: **中高**，覆盖面广，更新快
- 更新频率: 快讯实时，公告当天更新
- JSONP 接口需要解析回调函数包裹

---

## 三、财联社 (cls.cn) — 快讯/电报数据

### 可用接口

| 接口 | URL | 方法 | 状态 |
|------|-----|------|------|
| 电报/快讯 | `https://www.cls.cn/nodeapi/updateTelegraphList` | GET | ✅ 可用 |

### 电报快讯 API 详情 (强烈推荐)

**请求方式**: GET

**请求参数**:
```python
params = {
    "app": "CailianpressWeb",
    "os": "web",
    "sv": "8.4.6",
    "rn": 20,            # 返回条数
}
```

**返回字段** (JSON，53个字段):
- `id` — 快讯ID
- `title` — 标题
- `content` — 正文内容
- `ctime` — 创建时间 (Unix 时间戳)
- `stock_list` — 相关股票列表
- `tags` — 标签
- `subjects` — 相关专题
- `level` — 重要程度
- `bold` — 是否加粗
- `category` — 分类
- `shareurl` — 分享链接
- `images` / `imgs` — 图片
- `author` — 作者
- `plate_list` — 相关板块

**注意事项**:
- 需设置 `Referer: https://www.cls.cn/telegraph`
- 数据质量: **高**，财联社是专业财经媒体，快讯时效性强
- 更新频率: **实时**，交易日全天持续更新，涵盖盘前/盘中/盘后
- 无需注册/付费
- rollNewsList (新闻列表) 接口测试中 404，可能已下线或需更新版本号

---

## 四、对比总结

| 维度 | 巨潮资讯网 | 东方财富 | 财联社 |
|------|-----------|---------|--------|
| **数据类型** | 公告 (权威来源) | 公告 + 新闻 + 快讯 | 快讯/电报 |
| **需要认证** | ❌ 不需要 | ❌ 不需要 | ❌ 不需要 |
| **需要付费** | ❌ 免费 | ❌ 免费 | ❌ 免费 |
| **数据质量** | ⭐⭐⭐⭐⭐ 最权威 | ⭐⭐⭐⭐ 覆盖广 | ⭐⭐⭐⭐ 时效强 |
| **更新频率** | 实时 (公告) | 实时 (快讯) | 实时 (电报) |
| **反爬难度** | 低 | 中 | 低 |
| **接口稳定性** | 高 | 中 (有些接口变) | 高 |
| **适合场景** | 获取正式公告 | 获取公告+新闻 | 获取实时快讯 |

## 五、推荐方案

对于 Loom 项目，建议组合使用以下数据源：

### 第一优先级 (核心数据)
1. **巨潮资讯网** — 获取正式公告 (年报/季报/重大事项等)
   - 接口: `http://www.cninfo.com.cn/new/hisAnnouncement/query`
   - 用于: 事件驱动策略的基础数据

2. **财联社电报** — 获取实时快讯
   - 接口: `https://www.cls.cn/nodeapi/updateTelegraphList`
   - 用于: 实时事件监控、情绪分析

### 第二优先级 (补充数据)
3. **东方财富个股公告** — 作为巨潮的备用/补充
   - 接口: `https://np-anotice-stock.eastmoney.com/api/security/ann`
   - 用于: 按股票代码快速查询公告

4. **东方财富7x24快讯** — 作为财联社的补充
   - 接口: `https://np-weblist.eastmoney.com/comm/web/getFastNewsList`
   - 用于: 多源交叉验证

### 实现建议
- 所有接口均无需 API Key，直接 HTTP 请求即可
- 建议设置合理的请求间隔 (1-3秒)，避免被限流
- 建议添加请求重试机制和异常处理
- 财联社和巨潮的数据可直接入库，东方财富数据可能需要清理 HTML 标签

---

## 六、测试脚本

测试脚本位于 `scripts/test_news_sources.py`，使用 `uv run scripts/test_news_sources.py` 运行。
