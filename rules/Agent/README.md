# Agent 独立分流（Muse + Hark）

**策略组名称：`Agent`（首字母大写）。** 自 2026-10-23 起把 Muse 和 Hark 从其他 AI 服务分开选择代理出口（共 **5 条**规则）：

- `DOMAIN-SUFFIX,muse.ai`：Muse 个人 Agent
- `DOMAIN-SUFFIX,hark.com`：Hark AI
- `DOMAIN-SUFFIX,metaaivm.com`：Muse 虚拟机动态子域名及 Hatch WebSocket 网关
- `DOMAIN,hatch-api.meta.ai`：Muse 登录与认证 API
- `DOMAIN,agent.meta.ai`：Muse 入口与跳转

2026-12-29 补齐 Muse 专属连接域名；保留 Agent 在泛 AI 规则之前的匹配顺序。

**2026-12-20 调整**：已移除此前全局劫持的 `challenges.cloudflare.com`。Cloudflare Turnstile / Managed Challenge 会将 `cf_clearance` 与出口 IP 绑定，将其强制绑定到小众 `Agent` 组容易与主页面（`AI服务` / `节点选择`）形成跨出口 IP 分裂并触发无限验证循环；移除后交由客户端常规境外分流（`节点选择`）处理。

`meta.ai` / `ai.meta.com` 等共享的 Meta AI 域名**仍归属** [AI 综合规则](../AI/README.md)，避免把 Meta AI、Instagram、WhatsApp 的共享服务错误重定向到 Agent。真实 App 若访问其他 CDN 或通用平台域名，应以连接日志验证后再按专属域名补充，不建议扩大为全部 `meta.com`。

| 规则文件 | 客户端 | 引入方法 |
| --- | --- | --- |
| [Agent.list](Agent.list) | Surge / Loon / Shadowrocket | 作为独立远程规则，绑定到 `Agent` |
| [Agent.mrs](Agent.mrs) / [Agent.yaml](Agent.yaml) | Mihomo / Clash Meta | 优先 `behavior: domain, format: mrs`（亦保留 `classical` YAML 兼容） |
| [Agent.srs](Agent.srs) / [Agent.json](Agent.json) | sing-box / NetProxy | 二进制规则集 `format: binary` |
| [Agent.qx.list](Agent.qx.list) | Quantumult X | `filter_remote` 绑定策略 `Agent` |

> 本目录由 [`rules/sources/Agent.txt`](../sources/Agent.txt) 自动编译生成。

规则使用 `https://raw.githubusercontent.com/EpochTX/EpochTX/main/rules/Agent/` 前缀。优先于泛 AI / Google 规则，以确保 Muse 和 Hark 不被已存在的 AI 规则抢先匹配。选择 `Agent` 组的出口节点不影响其他 `AI服务`。
