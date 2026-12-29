# AI 综合分流规则

统一收录海外及国际化 AI：通用 AI、Agent、编程助手、API/模型平台、AI 搜索、图像、视频、音乐、语音服务。**中国大陆 AI 不纳入本策略**。更新：2026-12-21。

## 文件与平台

| 文件 | 客户端 | 用法 |
| --- | --- | --- |
| [AI.list](AI.list) | Surge、Loon、Shadowrocket | 普通远程规则集，**不含策略名**，由客户端绑定「AI服务」 |
| [AI.mrs](AI.mrs) / [AI.yaml](AI.yaml) | Mihomo / Clash Meta、OpenClash、Stash | 推荐 `type: http, behavior: domain, format: mrs`（纯域名二进制无损 Trie 匹配，兼顾 `nameserver-policy` 零线性扫描开销）；`AI.yaml` 保留作为经典文本兼容格式 |
| [AI.srs](AI.srs) / [AI.json](AI.json) | sing-box / NetProxy | 远程二进制规则集（`format: binary`，100% 完整保留全部 165 条规则） |
| [AI.qx.list](AI.qx.list) | Quantumult X | `[filter_remote]` 远程规则，示例 `force-policy=AI服务` |

> **维护方式**：本目录产物由单一事实源 [`rules/sources/AI.txt`](../sources/AI.txt) 经 `tools/build_rules.py` 与 GitHub Actions 自动编译生成，请勿直接手工修改编译产物。

原始地址前缀：`https://raw.githubusercontent.com/EpochTX/EpochTX/main/rules/AI/`

### 配置示例

Surge `[Rule]`：`RULE-SET,https://raw.githubusercontent.com/EpochTX/EpochTX/main/rules/AI/AI.list,AI服务,no-resolve`

Loon `[Remote Rule]`：`https://raw.githubusercontent.com/EpochTX/EpochTX/main/rules/AI/AI.list, policy=AI服务, tag=AI综合, enabled=true`

Mihomo / Clash `rule-providers`：
```yaml
  AI:
    type: http
    behavior: domain
    format: mrs
    path: ./rulesets/AI.mrs
    url: "https://raw.githubusercontent.com/EpochTX/EpochTX/main/rules/AI/AI.mrs"
    interval: 86400
```
在 `rules:` 中：`- RULE-SET,AI,AI服务`。

Quantumult X `[filter_remote]`：`https://raw.githubusercontent.com/EpochTX/EpochTX/main/rules/AI/AI.qx.list, tag=AI综合, force-policy=AI服务, enabled=true`。

## 范围和原则

- 共 **165 条**纯域名规则（`DOMAIN` / `DOMAIN-SUFFIX`）。包括 OpenAI/ChatGPT/Codex/Sora、WorkOS 登录主机、Claude、Gemini/AI Studio/DeepMind/NotebookLM/Labs/Flow/Jules/Antigravity、Copilot、Grok、Meta AI、Perplexity、Poe、AI.com、Mistral、Cursor、Windsurf、Kiro、OpenCode、Amp、Hugging Face、OpenRouter、Midjourney、Runway、Suno、ElevenLabs 等国际服务。
- 涵盖 ChatGPT 的静态和图片附件域名 `oaistatic.com`、`oaiusercontent.com`、`oaistatsig.com`、`cdn.openaimerge.com`、`openai-api.arkoselabs.com` 以及语音实时通信 `chatgpt.livekit.cloud` / `host.livekit.cloud` / `turn.livekit.cloud` 与 OpenAI 官方网络建议的 6 个 WorkOS 登录主机。
- **2026-12-21 纯净化与 `.mrs` 升级**：
  - 剔除 16 条通用第三方 SaaS 共享域名（`stripe.com`、`auth0.com`、`identrust.com`、`static.cloudflareinsights.com`、`sentry.io`、`intercom.io`、`intercomcdn.com`、`algolia.net`、`launchdarkly.com`、`segment.io`、`browser-intake-datadoghq.com`、`observeit.net`、`featuregates.org`、`api.statsig.com`、`events.statsigapi.net`、`client-api.arkoselabs.com`），彻底消除非 AI 网站的支付/登录出口 IP 割裂与连带 QUIC 阻断。
  - 剔除 2 条已失效/回收的 DigitalOcean `/32` IP（`24.199.123.28/32`、`64.23.132.171/32`）与宽泛关键词 `DOMAIN-KEYWORD,openai`，使 `AI` 规则集成为 100% 纯域名集合并无损编译为 Mihomo `.mrs`。
  - 补充 `sora.com`、`ai.studio`、`deepmind.google`、`labs.google.com`、`flow.google`、`mistral.com`、`windsurf.ai`、`kiro.dev`、`opencode.ai`、`ampcode.com`。
- 2026-12-20 已移除 `IP-ASN,20473`（Vultr 公有云）；维护时不得将共享云平台的整个 ASN 或通用第三方 SaaS 域名归入 AI 规则。
- **域名规则无法识别 URL 路径**。例如第三方搜索图片链接仍可能由外部图床提供，不一定命中「AI服务」。
- 中国大陆 AI 服务（包括 DeepSeek、通义千问、Kimi、豆包、智谱 GLM、MiniMax、腾讯元宝、文心、科大讯飞、Trae、MarsCode、Kling、PixVerse 等）不包含在此规则集中，仍由现有客户端的其它规则及兜底策略处理；**不代表一定直连**。
- 多平台文件均由 [`rules/sources/AI.txt`](../sources/AI.txt) 自动编译，在仓库根目录执行 `python -m unittest discover -s tests` 校验全部产物一致性与安全不变量。

## 优先级

必须放在 Google、Microsoft、游戏平台、国内通用规则及 FINAL/MATCH 之前。原有 `AI服务` 策略组名称保持不变，无需新增节点组。

## Agent 独立策略（2026-10-23 / 2026-12-20）

已把 `muse.ai` 从本 AI 综合规则分离至 [`../Agent`](../Agent/README.md)，并为 Hark 收录 `hark.com`；两者统一绑定客户端独立的 `Agent` 策略组。2026-12-20 起不再在 `Agent` 中全局劫持 `challenges.cloudflare.com`，避免与 `AI服务` / `节点选择` 产生出口 IP 分裂。`meta.ai`、`ai.meta.com` 是 Meta 通用服务，仍保留在 AI 规则；2026-12-29 将 Muse 专属 `metaaivm.com`、`hatch-api.meta.ai`、`agent.meta.ai` 补入 Agent，并补充精确认证、Graph、VM 边缘网关与 `metaaiusercontent.com` 内容域，由优先匹配的 Agent 规则处理。共享认证及内容请求也可能命中 Agent；不扩大到整个 Meta / Facebook 社交域。
