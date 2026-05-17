# akshare 产业链/概念板块/行业分类 API 调研报告

> 调研时间: 2026-05-11 17:04
> akshare 版本: 1.18.60
> 测试 API 数量: 11

## 一、API 概览

| # | API 名称 | 说明 | 状态 | 数据量 | 耗时 |
|---|---------|------|------|--------|------|
| 1 | `stock_board_concept_name_em` | 概念板块列表（东方财富） | ❌ 失败: HTTPSConnectionPool(host='79.push2.eastmoney.com', port=443): Max retries exceeded with url: /api/qt/clist/get?pn=1&pz=100&po=1&np=1&ut=bd1d9ddb04089700cf9c27f6f7426281&fltt=2&invt=2&fid=f12&fs=m%3A90+t%3A3+f%3A%2150&fields=f2%2Cf3%2Cf4%2Cf8%2Cf12%2Cf14%2Cf15%2Cf16%2Cf17%2Cf18%2Cf20%2Cf21%2Cf24%2Cf25%2Cf22%2Cf33%2Cf11%2Cf62%2Cf128%2Cf124%2Cf107%2Cf104%2Cf105%2Cf136 (Caused by ProxyError('Unable to connect to proxy', RemoteDisconnected('Remote end closed connection without response'))) | - | 0s |
| 2 | `stock_board_concept_cons_em` | 概念板块成分股（东方财富） | ❌ 失败: HTTPSConnectionPool(host='79.push2.eastmoney.com', port=443): Max retries exceeded with url: /api/qt/clist/get?pn=1&pz=100&po=1&np=1&ut=bd1d9ddb04089700cf9c27f6f7426281&fltt=2&invt=2&fid=f12&fs=m%3A90+t%3A3+f%3A%2150&fields=f2%2Cf3%2Cf4%2Cf8%2Cf12%2Cf14%2Cf15%2Cf16%2Cf17%2Cf18%2Cf20%2Cf21%2Cf24%2Cf25%2Cf22%2Cf33%2Cf11%2Cf62%2Cf128%2Cf124%2Cf107%2Cf104%2Cf105%2Cf136 (Caused by ProxyError('Unable to connect to proxy', RemoteDisconnected('Remote end closed connection without response'))) | - | 0s |
| 3 | `stock_board_industry_name_em` | 行业板块列表（东方财富） | ❌ 失败: HTTPSConnectionPool(host='17.push2.eastmoney.com', port=443): Max retries exceeded with url: /api/qt/clist/get?pn=1&pz=100&po=1&np=1&ut=bd1d9ddb04089700cf9c27f6f7426281&fltt=2&invt=2&fid=f3&fs=m%3A90+t%3A2+f%3A%2150&fields=f1%2Cf2%2Cf3%2Cf4%2Cf5%2Cf6%2Cf7%2Cf8%2Cf9%2Cf10%2Cf12%2Cf13%2Cf14%2Cf15%2Cf16%2Cf17%2Cf18%2Cf20%2Cf21%2Cf23%2Cf24%2Cf25%2Cf26%2Cf22%2Cf33%2Cf11%2Cf62%2Cf128%2Cf136%2Cf115%2Cf152%2Cf124%2Cf107%2Cf104%2Cf105%2Cf140%2Cf141%2Cf207%2Cf208%2Cf209%2Cf222 (Caused by ProxyError('Unable to connect to proxy', RemoteDisconnected('Remote end closed connection without response'))) | - | 0s |
| 4 | `stock_board_industry_cons_em` | 行业板块成分股（东方财富） | ❌ 失败: HTTPSConnectionPool(host='17.push2.eastmoney.com', port=443): Max retries exceeded with url: /api/qt/clist/get?pn=1&pz=100&po=1&np=1&ut=bd1d9ddb04089700cf9c27f6f7426281&fltt=2&invt=2&fid=f3&fs=m%3A90+t%3A2+f%3A%2150&fields=f1%2Cf2%2Cf3%2Cf4%2Cf5%2Cf6%2Cf7%2Cf8%2Cf9%2Cf10%2Cf12%2Cf13%2Cf14%2Cf15%2Cf16%2Cf17%2Cf18%2Cf20%2Cf21%2Cf23%2Cf24%2Cf25%2Cf26%2Cf22%2Cf33%2Cf11%2Cf62%2Cf128%2Cf136%2Cf115%2Cf152%2Cf124%2Cf107%2Cf104%2Cf105%2Cf140%2Cf141%2Cf207%2Cf208%2Cf209%2Cf222 (Caused by ProxyError('Unable to connect to proxy', RemoteDisconnected('Remote end closed connection without response'))) | - | 0s |
| 5 | `stock_board_concept_hist_em` | 概念板块历史行情（东方财富） | ❌ 失败: HTTPSConnectionPool(host='79.push2.eastmoney.com', port=443): Max retries exceeded with url: /api/qt/clist/get?pn=1&pz=100&po=1&np=1&ut=bd1d9ddb04089700cf9c27f6f7426281&fltt=2&invt=2&fid=f12&fs=m%3A90+t%3A3+f%3A%2150&fields=f2%2Cf3%2Cf4%2Cf8%2Cf12%2Cf14%2Cf15%2Cf16%2Cf17%2Cf18%2Cf20%2Cf21%2Cf24%2Cf25%2Cf22%2Cf33%2Cf11%2Cf62%2Cf128%2Cf124%2Cf107%2Cf104%2Cf105%2Cf136 (Caused by ProxyError('Unable to connect to proxy', RemoteDisconnected('Remote end closed connection without response'))) | - | 0s |
| 6 | `stock_board_industry_hist_em` | 行业板块历史行情（东方财富） | ❌ 失败: HTTPSConnectionPool(host='17.push2.eastmoney.com', port=443): Max retries exceeded with url: /api/qt/clist/get?pn=1&pz=100&po=1&np=1&ut=bd1d9ddb04089700cf9c27f6f7426281&fltt=2&invt=2&fid=f3&fs=m%3A90+t%3A2+f%3A%2150&fields=f1%2Cf2%2Cf3%2Cf4%2Cf5%2Cf6%2Cf7%2Cf8%2Cf9%2Cf10%2Cf12%2Cf13%2Cf14%2Cf15%2Cf16%2Cf17%2Cf18%2Cf20%2Cf21%2Cf23%2Cf24%2Cf25%2Cf26%2Cf22%2Cf33%2Cf11%2Cf62%2Cf128%2Cf136%2Cf115%2Cf152%2Cf124%2Cf107%2Cf104%2Cf105%2Cf140%2Cf141%2Cf207%2Cf208%2Cf209%2Cf222 (Caused by ProxyError('Unable to connect to proxy', RemoteDisconnected('Remote end closed connection without response'))) | - | 0s |
| 7 | `stock_board_concept_info_em` | 概念板块详细信息 | ❌ API 不存在 | - | 0s |
| 8 | `stock_board_industry_index_em` | 行业板块指数 | ❌ API 不存在 | - | 0s |
| 9 | `stock_board_函数列表` | akshare中所有stock_board相关函数 | ✅ 列出 | - | 0s |
| 10 | `stock_fund_flow_concept` | 概念板块资金流向 | ❌ no text parsed from document (line 0) | - | 0s |
| 11 | `stock_fund_flow_industry` | 行业板块资金流向 | ❌ no text parsed from document (line 0) | - | 0s |

## 二、详细测试结果

### 1. `stock_board_concept_name_em` — 概念板块列表（东方财富）

- **状态:** ❌ 失败: HTTPSConnectionPool(host='79.push2.eastmoney.com', port=443): Max retries exceeded with url: /api/qt/clist/get?pn=1&pz=100&po=1&np=1&ut=bd1d9ddb04089700cf9c27f6f7426281&fltt=2&invt=2&fid=f12&fs=m%3A90+t%3A3+f%3A%2150&fields=f2%2Cf3%2Cf4%2Cf8%2Cf12%2Cf14%2Cf15%2Cf16%2Cf17%2Cf18%2Cf20%2Cf21%2Cf24%2Cf25%2Cf22%2Cf33%2Cf11%2Cf62%2Cf128%2Cf124%2Cf107%2Cf104%2Cf105%2Cf136 (Caused by ProxyError('Unable to connect to proxy', RemoteDisconnected('Remote end closed connection without response')))
- **数据量:** 0 行 × 0 列
- **耗时:** 0s

### 2. `stock_board_concept_cons_em` — 概念板块成分股（东方财富）

**调用参数:** `symbol='人工智能'`

- **状态:** ❌ 失败: HTTPSConnectionPool(host='79.push2.eastmoney.com', port=443): Max retries exceeded with url: /api/qt/clist/get?pn=1&pz=100&po=1&np=1&ut=bd1d9ddb04089700cf9c27f6f7426281&fltt=2&invt=2&fid=f12&fs=m%3A90+t%3A3+f%3A%2150&fields=f2%2Cf3%2Cf4%2Cf8%2Cf12%2Cf14%2Cf15%2Cf16%2Cf17%2Cf18%2Cf20%2Cf21%2Cf24%2Cf25%2Cf22%2Cf33%2Cf11%2Cf62%2Cf128%2Cf124%2Cf107%2Cf104%2Cf105%2Cf136 (Caused by ProxyError('Unable to connect to proxy', RemoteDisconnected('Remote end closed connection without response')))
- **数据量:** 0 行 × 0 列
- **耗时:** 0s

### 3. `stock_board_industry_name_em` — 行业板块列表（东方财富）

- **状态:** ❌ 失败: HTTPSConnectionPool(host='17.push2.eastmoney.com', port=443): Max retries exceeded with url: /api/qt/clist/get?pn=1&pz=100&po=1&np=1&ut=bd1d9ddb04089700cf9c27f6f7426281&fltt=2&invt=2&fid=f3&fs=m%3A90+t%3A2+f%3A%2150&fields=f1%2Cf2%2Cf3%2Cf4%2Cf5%2Cf6%2Cf7%2Cf8%2Cf9%2Cf10%2Cf12%2Cf13%2Cf14%2Cf15%2Cf16%2Cf17%2Cf18%2Cf20%2Cf21%2Cf23%2Cf24%2Cf25%2Cf26%2Cf22%2Cf33%2Cf11%2Cf62%2Cf128%2Cf136%2Cf115%2Cf152%2Cf124%2Cf107%2Cf104%2Cf105%2Cf140%2Cf141%2Cf207%2Cf208%2Cf209%2Cf222 (Caused by ProxyError('Unable to connect to proxy', RemoteDisconnected('Remote end closed connection without response')))
- **数据量:** 0 行 × 0 列
- **耗时:** 0s

### 4. `stock_board_industry_cons_em` — 行业板块成分股（东方财富）

**调用参数:** `symbol='半导体'`

- **状态:** ❌ 失败: HTTPSConnectionPool(host='17.push2.eastmoney.com', port=443): Max retries exceeded with url: /api/qt/clist/get?pn=1&pz=100&po=1&np=1&ut=bd1d9ddb04089700cf9c27f6f7426281&fltt=2&invt=2&fid=f3&fs=m%3A90+t%3A2+f%3A%2150&fields=f1%2Cf2%2Cf3%2Cf4%2Cf5%2Cf6%2Cf7%2Cf8%2Cf9%2Cf10%2Cf12%2Cf13%2Cf14%2Cf15%2Cf16%2Cf17%2Cf18%2Cf20%2Cf21%2Cf23%2Cf24%2Cf25%2Cf26%2Cf22%2Cf33%2Cf11%2Cf62%2Cf128%2Cf136%2Cf115%2Cf152%2Cf124%2Cf107%2Cf104%2Cf105%2Cf140%2Cf141%2Cf207%2Cf208%2Cf209%2Cf222 (Caused by ProxyError('Unable to connect to proxy', RemoteDisconnected('Remote end closed connection without response')))
- **数据量:** 0 行 × 0 列
- **耗时:** 0s

### 5. `stock_board_concept_hist_em` — 概念板块历史行情（东方财富）

- **状态:** ❌ 失败: HTTPSConnectionPool(host='79.push2.eastmoney.com', port=443): Max retries exceeded with url: /api/qt/clist/get?pn=1&pz=100&po=1&np=1&ut=bd1d9ddb04089700cf9c27f6f7426281&fltt=2&invt=2&fid=f12&fs=m%3A90+t%3A3+f%3A%2150&fields=f2%2Cf3%2Cf4%2Cf8%2Cf12%2Cf14%2Cf15%2Cf16%2Cf17%2Cf18%2Cf20%2Cf21%2Cf24%2Cf25%2Cf22%2Cf33%2Cf11%2Cf62%2Cf128%2Cf124%2Cf107%2Cf104%2Cf105%2Cf136 (Caused by ProxyError('Unable to connect to proxy', RemoteDisconnected('Remote end closed connection without response')))
- **数据量:** 0 行 × 0 列
- **耗时:** 0s

### 6. `stock_board_industry_hist_em` — 行业板块历史行情（东方财富）

- **状态:** ❌ 失败: HTTPSConnectionPool(host='17.push2.eastmoney.com', port=443): Max retries exceeded with url: /api/qt/clist/get?pn=1&pz=100&po=1&np=1&ut=bd1d9ddb04089700cf9c27f6f7426281&fltt=2&invt=2&fid=f3&fs=m%3A90+t%3A2+f%3A%2150&fields=f1%2Cf2%2Cf3%2Cf4%2Cf5%2Cf6%2Cf7%2Cf8%2Cf9%2Cf10%2Cf12%2Cf13%2Cf14%2Cf15%2Cf16%2Cf17%2Cf18%2Cf20%2Cf21%2Cf23%2Cf24%2Cf25%2Cf26%2Cf22%2Cf33%2Cf11%2Cf62%2Cf128%2Cf136%2Cf115%2Cf152%2Cf124%2Cf107%2Cf104%2Cf105%2Cf140%2Cf141%2Cf207%2Cf208%2Cf209%2Cf222 (Caused by ProxyError('Unable to connect to proxy', RemoteDisconnected('Remote end closed connection without response')))
- **数据量:** 0 行 × 0 列
- **耗时:** 0s

### 7. `stock_board_concept_info_em` — 概念板块详细信息

- **状态:** ❌ API 不存在
- **数据量:** 0 行 × 0 列
- **耗时:** 0s

### 8. `stock_board_industry_index_em` — 行业板块指数

- **状态:** ❌ API 不存在
- **数据量:** 0 行 × 0 列
- **耗时:** 0s

### 9. `stock_board_函数列表` — akshare中所有stock_board相关函数

- **状态:** ✅ 列出
- **数据量:** 0 行 × 0 列
- **耗时:** 0s
- **备注:** 共19个: stock_board_change_em, stock_board_concept_cons_em, stock_board_concept_hist_em, stock_board_concept_hist_min_em, stock_board_concept_index_ths, stock_board_concept_info_ths, stock_board_concept_name_em, stock_board_concept_name_ths, stock_board_concept_spot_em, stock_board_concept_summary_ths, stock_board_industry_cons_em, stock_board_industry_hist_em, stock_board_industry_hist_min_em, stock_board_industry_index_ths, stock_board_industry_info_ths, stock_board_industry_name_em, stock_board_industry_name_ths, stock_board_industry_spot_em, stock_board_industry_summary_ths

### 10. `stock_fund_flow_concept` — 概念板块资金流向

- **状态:** ❌ no text parsed from document (line 0)
- **数据量:** 0 行 × 0 列
- **耗时:** 0s

### 11. `stock_fund_flow_industry` — 行业板块资金流向

- **状态:** ❌ no text parsed from document (line 0)
- **数据量:** 0 行 × 0 列
- **耗时:** 0s

## 三、对 Loom 项目的用途评估

### 3.1 概念板块数据

- **stock_board_concept_name_em**: 提供 A 股全部概念板块列表（含板块代码、涨跌幅、换手率等），
  可用于构建概念板块全景图，追踪热点概念轮动。
- **stock_board_concept_cons_em**: 获取指定概念板块的成分股列表，
  可用于在 Loom 中建立「概念 → 个股」的映射关系，辅助产业链穿透分析。
- **stock_board_concept_hist_em**: 概念板块的历史 K 线数据，
  可用于回测概念板块轮动策略、计算板块动量因子。

### 3.2 行业板块数据

- **stock_board_industry_name_em**: 东方财富行业板块分类体系，
  是 Loom 系统中行业分类的基础数据源。
- **stock_board_industry_cons_em**: 行业板块成分股，
  可用于构建「行业 → 个股」映射，支持行业轮动分析。
- **stock_board_industry_hist_em**: 行业板块历史行情，
  支持行业轮动策略回测。

### 3.3 产业链穿透

- akshare 中没有专门的「产业链」API，但概念板块中包含大量产业链相关概念（如「新能源汽车产业链」、「光伏产业链」等），
  可通过概念板块 + 成分股的方式实现产业链穿透。
- 建议在 Loom 中维护一个「产业链概念映射表」，将概念板块与产业链上中下游关联。

### 3.4 资金流向

- 概念板块/行业板块资金流向数据可用于判断市场资金偏好，
  作为 Loom 中「市场情绪」模块的输入信号。

### 3.5 更新频率建议

| 数据类型 | 建议更新频率 | 说明 |
|---------|------------|------|
| 概念/行业板块列表 | 每日 | 板块列表偶尔会新增 |
| 板块成分股 | 每日 | 成分股可能调整 |
| 板块历史行情 | 每日收盘后 | 用于回测和因子计算 |
| 资金流向 | 盘中/每日 | 盘中可实时跟踪 |

### 3.6 与 Loom 架构的集成建议

1. **数据层**: 将板块列表、成分股映射存入 SQLite，建立索引
2. **分析层**: 基于板块行情数据计算板块动量、轮动因子
3. **信号层**: 结合资金流向数据生成板块信号
4. **展示层**: 在 Scout agent 中提供板块穿透查询能力

## 四、akshare 中所有 stock_board 相关函数

- `stock_board_change_em`
- `stock_board_concept_cons_em`
- `stock_board_concept_hist_em`
- `stock_board_concept_hist_min_em`
- `stock_board_concept_index_ths`
- `stock_board_concept_info_ths`
- `stock_board_concept_name_em`
- `stock_board_concept_name_ths`
- `stock_board_concept_spot_em`
- `stock_board_concept_summary_ths`
- `stock_board_industry_cons_em`
- `stock_board_industry_hist_em`
- `stock_board_industry_hist_min_em`
- `stock_board_industry_index_ths`
- `stock_board_industry_info_ths`
- `stock_board_industry_name_em`
- `stock_board_industry_name_ths`
- `stock_board_industry_spot_em`
- `stock_board_industry_summary_ths`
