# AI 综合分流规则

统一收录海外及国际化 AI：通用 AI、Agent、编程助手、API/模型平台、AI 搜索、图像、视频、音乐、语音服务。**中国大陆 AI 不纳入本策略**。更新：2026-12-20。

## 文件与平台

| 文件 | 客户端 | 用法 |
| --- | --- | --- |
| [AI.list](AI.list) | Surge、Loon、Shadowrocket | 普通远程规则集，**不含策略名**，由客户端绑定「AI服务」 |
| [AI.yaml](AI.yaml) | Mihomo / Clash Meta、OpenClash、Stash | rule-provider：`type: http, behavior: classical, format: yaml`（含关键词与 IP-CIDR，不编译 `.mrs` 以防语义损失） |
| [AI.srs](AI.srs) / [AI.json](AI.json) | sing-box / NetProxy | 远程二进制规则集（`format: binary`，100% 完整保留全部 174 条规则） |
| [AI.qx.list](AI.qx.list) | Quantumult X | `[filter_remote]` 远程规则，示例 `force-policy=AI服务` |

> **维护方式**：本目录产物由单一事实源 [`rules/sources/AI.txt`](../sources/AI.txt) 经 `tools/build_rules.py` 与 GitHub Actions 自动编译生成，请勿直接手工修改编译产物。

原始地址前缀：`https://raw.githubusercontent.com/EpochTX/EpochTX/main/rules/AI/`

### 配置示例

Surge `[Rule]`：`RULE-SET,https://raw.githubusercontent.com/EpochTX/EpochTX/main/rules/AI/AI.list,AI服务`

Loon `[Remote Rule]`：`https://raw.githubusercontent.com/EpochTX/EpochTX/main/rules/AI/AI.list, policy=AI服务, tag=AI综合, enabled=true`

Mihomo / Clash `rule-providers`：
```yaml
  AI:
    type: http
    behavior: classical
    format: yaml
    path: ./rulesets/AI.yaml
    url: "https://raw.githubusercontent.com/EpochTX/EpochTX/main/rules/AI/AI.yaml"
    interval: 86400
```
在 `rules:` 中：`- RULE-SET,AI,AI服务`。

Quantumult X `[filter_remote]`：`https://raw.githubusercontent.com/EpochTX/EpochTX/main/rules/AI/AI.qx.list, tag=AI综合, force-policy=AI服务, enabled=true`。

## 范围和原则

- 共 **174 条**规则（原 168 条 + OpenAI 官方网络建议的 6 个 WorkOS 登录主机；保留原 12 类及兼容扩展）。包括 OpenAI/ChatGPT/Codex、Claude、Gemini/AI Studio/NotebookLM、Copilot、Grok、Meta AI、Perplexity、Poe、AI.com、Cursor、Windsurf、Hugging Face、OpenRouter、Midjourney、Runway、Suno、ElevenLabs 等国际服务。
- 涵盖 ChatGPT 的静态和图片附件域名 `oaistatic.com`、`oaiusercontent.com`、`cdn.openaimerge.com`，以及其它已知的专属资源域名。主要参考 [OpenAI 网络建议](https://help.openai.com/en/articles/9247338-network-recommendations-for-chatgpt-errors-on-web-and-apps) 和 [blackmatrix7 OpenAI 规则](https://github.com/blackmatrix7/ios_rule_script/blob/master/rule/Surge/OpenAI/OpenAI.list)，保留其 35 条规则中的 34 条（主列表已有 13 条，末尾兼容区追加 21 条）；排除 Vultr 公有云 ASN AS20473，避免将普通云服务误分流至 AI。
- 现在包含精确域名、域名后缀、`DOMAIN-KEYWORD` 和精确 `IP-CIDR`（IP 类规则均附带 `no-resolve`，避免对未命中的普通域名触发额外 DNS 解析）。2026-12-20 移除 `IP-ASN,20473`（Vultr 公有云）；维护时不得将共享云平台的整个 ASN 归入 AI 规则。`stripe.com`、`auth0.com`、`sentry.io` 等原有兼容共享域名仍保留，可能产生少量非 AI 流量误匹配。
- **域名规则无法识别 URL 路径**。例如第三方搜索图片链接仍可能由外部图床提供，不一定命中「AI服务」。有些产品的登录、验证码、支付流程依赖共享平台域名，默认仍走其它分流。
- 中国大陆 AI 服务（包括 DeepSeek、通义千问、Kimi、豆包、智谱 GLM、MiniMax、腾讯元宝、文心、科大讯飞、Trae、MarsCode、Kling、PixVerse 等）不包含在此规则集中，仍由现有客户端的其它规则及兜底策略处理；**不代表一定直连**。
- 规则集只决定**往哪个策略组走**，不保证节点带宽、丢包、IP 质量或图片下载速度。排查图片卡顿应查看请求记录中的实际域名、命中规则、出口节点、连接/下载耗时。
- 服务随时调整域名，不能保证囊括互联网上的全部 AI。已停用的历史业务和未经核实的共享域名不做盲目收录。
- 已逐条比对旧版「智能助理」的 [blackmatrix7 OpenAI.list（35 条）](https://github.com/blackmatrix7/ios_rule_script/blob/master/rule/Surge/OpenAI/OpenAI.list)：保留其中 34 条（已有 13 条，追加 21 条），主动排除共享 Vultr ASN AS20473。新增兼容规则统一放在文件末尾的 `blackmatrix7` 小节，便于日后审计、回滚。共享的 Cloudflare 验证域名 `challenges.cloudflare.com` 曾于 2026-11-15 迁至 `Agent`，已于 2026-12-20 从 `Agent` 移除，避免跨出口 IP 分裂导致人机验证循环。
- 多平台文件均由 [`rules/sources/AI.txt`](../sources/AI.txt) 自动编译，避免不同客户端策略漂移。在仓库根目录执行 `python -m unittest discover -s tests`，检查全部产物一致且未重新引入 AS20473。

## 优先级

必须放在 Google、Microsoft、游戏平台、国内通用规则及 FINAL/MATCH 之前。原有 `AI服务` 策略组名称保持不变，无需新增节点组。

## Agent 独立策略（2026-10-23 / 2026-12-20）

已把 `muse.ai` 从本 AI 综合规则分离至 [`../Agent`](../Agent/README.md)，并为 Hark 收录 `hark.com`；两者统一绑定客户端独立的 `Agent` 策略组。2026-12-20 起不再在 `Agent` 中全局劫持 `challenges.cloudflare.com`，避免与 `AI服务` / `节点选择` 产生出口 IP 分裂。`meta.ai`、`ai.meta.com` 是 Meta 通用服务，仍保留在 AI 规则，避免误伤非 Muse 流量。
