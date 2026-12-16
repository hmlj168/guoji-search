---
name: guoji-search
description: |
  Integrated international (non-Chinese) web search using all available tools:
  Tavily, Exa, Serper, AnySearch, WebSearch, Fetch.
  Use when needing to search international/English sources, research global topics,
  scrape social media, or when Chinese search (hermes-search) returns insufficient results.
  Triggers: "search internationally", "国外搜索", "overseas search", "global search",
  "English search", "search in English", any mention of tavily/exa/serper/anysearch,
  or when research requires non-Chinese sources. Also use when the user mentions
  specific platforms like Reddit, X/Twitter, TikTok, Instagram, YouTube, LinkedIn for data gathering.
  Proactive: if a query is in English or about international topics, invoke this skill
  rather than defaulting to Chinese search tools.
  Also triggers when user enters a Chinese query about international topics
  — automatically translates Chinese→English before searching.
version: 1.2.0
compatibility:
  required_mcp_tools:
    - mcp__tavily__tavily_search
    - mcp__tavily__tavily_extract
    - mcp__tavily__tavily_map
    - mcp__tavily__tavily_crawl
    - mcp__tavily__tavily_research
    - mcp__exa__web_search_exa
    - mcp__exa__web_fetch_exa
    - mcp__fetch__fetch
    - mcp__anysearch__search
    - mcp__anysearch__batch_search
    - mcp__anysearch__extract
    - mcp__anysearch__get_sub_domains
  required_files:
    - ~/.config/guoji-search/serper-token.txt
    - ~/.config/guoji-search/anysearch-token.txt
---

# International Search

## Core Rules — 必须遵守

### 规则 1：至少用 2 个不同渠道

**每次搜索必须至少使用 2 种不同类型的搜索渠道。** 不允许只用单工具搜完交差。

| 正确 ✅ | 错误 ❌ |
|---------|---------|
| 先用 Exa 搜一遍，再用 Serper 搜一遍，对比结果 | 只用 Tavily 搜一次就出报告 |
| Tavily 搜 + AnySearch 垂直领域补充 | 只用 WebSearch |
| Serper 搜 Google + Tavily site 搜索 | 只看一个来源 |

### 规则 2：交叉验证是必做步骤，不是可选项

每条关键结论必须标注：
- **几路来源一致** — 至少 2 个独立源确认同一事实
- **只有一个来源** — 标注 "仅单源，需核实"
- **来源之间有冲突** — 标注冲突点

### 规则 3：输出必须带交叉验证表

### 规则 4：中文 query 自动翻译成英文

用户可能拿中文搜国际内容。搜之前必须翻译：

| 用户输入 | → | 实际搜索用 |
|---------|---|----------|
| "美国 AI 监管最新政策" | → | "US AI regulation latest policy 2026" |
| "特斯拉股价" | → | "Tesla stock price" |
| "Apple 2026 新品" | → | "Apple 2026 new products" |

直接在搜索工具里用英文 query，但输出结果可以用中文回复用户。这样搜索渠道（Tavily/Exa/Serper/AnySearch）才能返回准确结果。

搜索结果末尾必须附交叉验证表（见 Response Format 章节）。

---

## Overview

| Channel | Access Method | Strength | Cost |
|---------|--------------|----------|------|
| **Tavily** | MCP (5 tools) | General web, deep crawl, research | 无额外限额 |
| **Exa** | MCP (2 tools) | Semantic/developer search | API quota |
| **Serper** | curl → `google.serper.dev` | Google search, 7 endpoint types | 2000 free/mo |
| **AnySearch** | MCP JSON-RPC → `api.anysearch.com` | 22 vertical domains, agent-optimized | 1000 free/day |
| **WebSearch** | Built-in | Generic fallback | Free |
| **Fetch** | MCP | URL → Markdown | Free |

---

## Tool Usage Reference

### 1. Tavily (MCP — 5 tools)

Primary general search. No usage limit on MCP.

```
tavily_search({ query, search_depth: "basic|advanced", max_results: 5 })
tavily_extract({ urls: ["..."] })
tavily_map({ url: "..." })
tavily_crawl({ url: "...", max_depth: 2 })
tavily_research({ input: "...", model: "auto|mini|pro" })
```

**GFW:** Tavily 可用，实测无阻断。

### 2. Exa (MCP — 2 tools)

Semantic search for developer content and meaning-based lookups.

```
exa__web_search_exa({ query: "...", numResults: 10 })
exa__web_fetch_exa({ urls: ["..."], maxCharacters: 3000 })
```

### 3. Serper (Direct API — curl)

Google search API. 7 endpoint types. Fast, cheap, works through GFW.

**Endpoint:** `https://google.serper.dev/{type}`
**Auth:** `X-API-KEY: $(cat ~/.config/guoji-search/serper-token.txt)`
**Method:** POST, JSON body: `{"q": "...", "gl": "us", "hl": "en", "num": 10}`

| Type | Use |
|------|-----|
| `search` | General web |
| `news` | News (supports `tbs: "qdr:w"` time filter) |
| `images` | Image search |
| `scholar` | Academic papers |
| `videos` / `places` / `shopping` | Specialized |

### 4. AnySearch (MCP — 4 tools)

Aggregate search across 17 vertical domains. Returns structured Markdown. 1000 free calls/day. 已注册为 MCP Server，可直接调用。

**Available tools:**
- `mcp__anysearch__search({ query, max_results?, domain?, sub_domain?, sub_domain_params? })` — general or vertical search
- `mcp__anysearch__batch_search({ queries: [{query, domain?, sub_domain?, sub_domain_params?}] })` — 1-5 parallel queries
- `mcp__anysearch__extract({ url })` — URL → Markdown
- `mcp__anysearch__get_sub_domains({ domain?, domains? })` — list available vertical domains

**17 vertical domains:** `general`, `resource`, `social_media`, `finance`, `academic`, `legal`, `health`, `business`, `security`, `ip`, `code`, `energy`, `environment`, `agriculture`, `travel`, `film`, `gaming`

```
# General search — no domain needed
mcp__anysearch__search({ query: "your query", max_results: 5 })

# Vertical search — call get_sub_domains FIRST to discover valid sub_domain + params
mcp__anysearch__get_sub_domains({ domains: ["finance", "academic"] })
# → use returned sub_domain in search:
mcp__anysearch__search({ query: "your query", domain: "finance", sub_domain: "finance.us_stock", max_results: 5 })

# Batch search — 1-5 queries in parallel (推荐：混合 general + vertical)
mcp__anysearch__batch_search({ queries: [
  { query: "GPT-5 latest news", max_results: 3 },
  { query: "GPT-5 benchmark results", domain: "academic", sub_domain: "academic.search", max_results: 3 }
]})

# URL extraction
mcp__anysearch__extract({ url: "https://..." })
```

**IMPORTANT:** For vertical search (with `domain`), you MUST call `get_sub_domains` first to get valid `sub_domain` and `sub_domain_params` values. Never guess domain parameters.

**When to use:** Deep research on specific verticals (tech, finance, academic, security, legal, code). Use `batch_search` for parallel queries to save time. Also use `extract` as URL→Markdown reader.

# Extract URL content
curl -s $MCP -H "$AUTH" -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"tools/call","id":1,
    "params":{"name":"extract","arguments":{"url":"https://..."}}}'
```

**IMPORTANT:** For vertical search (with `domain`), you MUST call `get_sub_domains` first to get valid `sub_domain` and `sub_domain_params` values. Never guess domain parameters.

**When to use:** Deep research on specific verticals (tech, finance, academic, security, legal, code). Use `batch_search` for parallel queries to save time.

### 5. WebSearch / WebFetch (Built-in)

Generic fallback.
```
WebSearch — general web search
WebFetch — fetch URL content as markdown
```

### 6. Fetch (MCP)

URL to clean markdown.
```
mcp__fetch__fetch({ url: "..." })
```

---

## Search Workflows

### Standard Search (2+ 渠道, 必须交叉验证)

```
1. 渠道 A: 主搜索工具
   - Exa 语义搜索 或 Tavily search
   - 至少获取 5-10 条结果

2. 渠道 B: 第二搜索工具
   - 与渠道 A 不同工具
   - 例如: Serper Google 搜索 或 AnySearch 垂直搜索
   - 对比结果是否有差异

3. 正文读取
   - 对关键结果用 Fetch 或 WebFetch 读全文
   - 跨来源比对信息一致性

4. 交叉验证
   - 每条结论标注来源数量和一致性
   - 有冲突的结论单独说明

5. 输出
   - 结构化表格 + 交叉验证表
```

### Deep Research (3+ 渠道)

```
1. AnySearch batch_search (3-5 并行查询) — 快速覆盖多个维度
   或 Exa 语义搜索 (多轮不同关键词)

2. 渠道 B: Serper 或 Tavily — 补充搜索结果

3. 正文提取: Fetch 读取关键页面

4. 渠道 C (需要时): AnySearch 垂直领域或 Tavily 深度爬取

5. 交叉验证: 所有结论标注来源数量和一致性

6. 输出: 完整报告含交叉验证表
```

### Social Media

```
1. Tavily site:reddit.com 或 Serper site:x.com
2. AnySearch social_media 领域搜索
3. 交叉验证同一讨论在不同平台的反映
```

### When Behind GFW

```
1. Exa (语义搜索, 不被墙)
2. Serper (Google 搜索结果, 不被墙)
3. AnySearch (香港服务, 通常可用)
4. Fetch/WebFetch (URL 提取)
5. WebSearch (内置后备)
```

---

## Response Format — 强制模板

每次搜索结果必须包含以下两部分：

### 第一部分：结果表

```markdown
## 搜索结果: [主题]

**搜索时间:** 2026-06-22
**工具链:** [工具A] → [工具B] → [工具C]

| # | 标题 | 来源 | 日期 | URL |
|---|------|------|------|-----|
| 1 | ... | TechCrunch | 2026-06-20 | https://... |
| 2 | ... | Reddit r/programming | 2026-06-18 | https://... |
```

### 第二部分：交叉验证表 — 必填

```markdown
## 交叉验证

| 关键发现 | 来源数量 | 来源列表 | 一致性 |
|---------|---------|---------|--------|
| GPT-5.6 即将发布 | 3 | TechCrunch, AI Weekly, TestingCatalog | ✅ 一致 |
| 定价方案未公布 | 1 | 仅 TechCrunch 提及 | ⚠️ 单源 |
| 性能争议 | 2 | Gary Marcus(批评) / NVIDIA(正面) | 🔶 有冲突 |

**跨源引用:** [Yes/No]
**可信度:** [高/中/低]
**工具链:** [所用工具的完整链路]
```

---

## Cost & Priority

| Tool | Priority | Use When |
|------|----------|----------|
| Serper | 1st (free, fast) | Google search needed |
| Exa | 1st (GFW-friendly) | General semantic search |
| AnySearch | 2nd | Vertical/academic/deep |
| WebSearch | Fallback | All else fails |
| Fetch | On-demand | URL content extraction |

**排序逻辑:** 免费且快的放前面，付费的放后面。
