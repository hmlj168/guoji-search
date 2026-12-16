# 国际搜索技能 · International Search Skill

> 一个让 AI 助手「像专业研究员一样搜海外」的技能：**不止搜得多，还逼自己用多个渠道互相验证。**

`guoji-search` 是一套可直接装进 AI Agent（Claude Code / Hermes Agent 等支持 SKILL.md 的运行时）的搜索工作流。它把 Tavily、Exa、Serper、AnySearch、内置 WebSearch、Fetch 六个渠道整合成一条流水线，并把「多源交叉验证」写成硬性规则——**单源结论必须打上「⚠️ 待核实」标签，不许糊弄成事实**。

---

## ✨ 为什么值得用

### 🔀 强制多渠道路由 —— 不允许「搜一次就交差」
技能明确规定每次搜索至少使用 **2 种不同类型渠道**，并给出工具优先级：
Serper / Exa 打头（免费且快）、AnySearch 补充垂直领域、WebSearch 兜底。深度研究自动升级到 **3+ 渠道**。

### 🧾 交叉验证表 —— 输出自带「证据等级」
每次结果都必须附带交叉验证表，逐条关键结论标注：

| 关键发现 | 来源数 | 来源 | 一致性 |
|---|---|---|---|
| 新版本即将发布 | 3 | TechCrunch, AI Weekly, TestingCatalog | ✅ 一致 |
| 定价方案 | 1 | 仅 TechCrunch | ⚠️ 需核实 |
| 性能评价 | 2 | 批评方 / 官方方 | 🔶 有冲突 |

### 🌏 中文问，自动英文化再搜
用中文搜海外资讯常常搜不到点子上。技能内置规则：中文 query **先翻译成英文再检索**，结果仍可用中文回复。

### 🕸️ 六个渠道，一个都不浪费
- **Tavily**（MCP ×5 工具）：通用搜索、深度爬取、research 模式
- **Exa**（MCP ×2 工具）：语义 / 开发者向搜索
- **Serper**（直连 API）：Google 7 种终点（web / news / images / scholar / videos / places / shopping），带脚本封装
- **AnySearch**（MCP ×4 工具）：17 个垂直领域 + 1–5 路并行 `batch_search`
- **WebSearch / Fetch**：兜底与 URL→Markdown
- 附带 GFW 环境下的推荐降级顺序（Exa → Serper → AnySearch → Fetch）

### 📱 社交与社区也能搜
Reddit、X/Twitter、TikTok、Instagram、YouTube、LinkedIn 的站点级检索与 `social_media` 垂直领域，用于抓取真实讨论。

### 📊 自带评测，用数据说话
`evals/evals.json` 三个真实场景（通用英文新闻、Reddit 社区调研、深度主题研究），`benchmarks/benchmark.md` 给出实测：**通过率 100% vs 92%（无技能对照组）**，代价是多约 6.5k tokens、多 34 秒——用一点口粮换可核验的结论。

---

## 📦 安装

**Claude Code / 兼容 SKILL.md 的运行时：**

```bash
mkdir -p ~/.claude/skills
cp -r . ~/.claude/skills/guoji-search
```

**Hermes Agent：**

```bash
mkdir -p ~/.hermes/skills/research
cp -r . ~/.hermes/skills/research/guoji-search
```

### 依赖与密钥

| 渠道 | 需要什么 |
|---|---|
| Tavily / Exa / Fetch / AnySearch(MCP) | 在运行时的 MCP 配置里挂上对应服务器 |
| Serper | `~/.config/guoji-search/serper-token.txt`（或环境变量 `SERPER_TOKEN_FILE`），2000 次/月免费 |
| AnySearch | `~/.config/guoji-search/anysearch-token.txt`，1000 次/天免费 |
| 内置 WebSearch | 无需配置 |

```bash
mkdir -p ~/.config/guoji-search
printf '%s' "$SERPER_KEY" > ~/.config/guoji-search/serper-token.txt && chmod 600 ~/.config/guoji-search/serper-token.txt
printf '%s' "$ANYSEARCH_KEY" > ~/.config/guoji-search/anysearch-token.txt && chmod 600 ~/.config/guoji-search/anysearch-token.txt
```

Serper 脚本可直接用：

```bash
python3 scripts/serper_search.py "latest AI regulation news" --type news --num 10
python3 scripts/serper_search.py "agentic RAG survey" --type scholar --num 5
```

> 仓库内不含任何真实密钥；token 文件放在仓库之外，需自行创建并设 600 权限。

---

## 🗺️ 仓库结构

```
SKILL.md                     # 技能主文件：规则、渠道、工作流、输出模板
scripts/serper_search.py     # Serper Google 搜索命令行封装（6 种搜索类型）
evals/evals.json             # 三个评测任务（通用 / 社区 / 深度研究）
benchmarks/benchmark.md      # 有技能 vs 无技能对照结果
```

---

## 📝 使用示例

用户说：「帮我搜一下最近关于 GPT-5 发布的最新英文新闻」

技能会：翻译 → Serper/Tavily 搜英文 → Exa 语义补充 → 抓取正文 → 输出**结果表 + 交叉验证表**，其中单源信息会被明确标成「⚠️ 单源」。用户只说一句中文，拿到的是带证据等级的中文报告。

---

## 📄 许可

MIT License，见 [LICENSE](LICENSE)。
