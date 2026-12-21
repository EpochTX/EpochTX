# 自定义规则单一事实源（SSOT）

本目录是 `rules/` 下全部跨平台分流规则的**唯一编辑入口**。修改任一 `*.txt` 后，执行 `python tools/build_rules.py`（或推送至 `main` 由 `.github/workflows/build-rules.yml` 自动触发），即可同步编译并校验以下目标格式：

| 源文件 | 规则数 | 输出格式 | 说明 |
| --- | --- | --- | --- |
| [AI.txt](AI.txt) | 165 | `.list`、`.yaml`、`.mrs`、`.qx.list`、`.json`、`.srs` | 国际 AI 综合纯域名规则（含 WorkOS 登录主机与 LiveKit 语音中继，排除通用第三方 SaaS 与失效 IP，支持 Mihomo 无损 `.mrs`） |
| [Agent.txt](Agent.txt) | 2 | `.list`、`.yaml`、`.mrs`、`.qx.list`、`.json`、`.srs` | Muse / Hark 独立分流 |
| [HKBank.txt](HKBank.txt) | 48 | `.list`、`.yaml`、`.mrs`、`.qx.list`、`.json`、`.srs`、`../HKBank.lsr` | 香港零售与数字银行直连规则 |
| [Direct.txt](Direct.txt) | 1 | `.list`、`.yaml`、`.mrs`、`.qx.list`、`.json`、`.srs` | 自定义直连白名单（置于通用应用与境外规则之前） |
| [AdSDK.txt](AdSDK.txt) | 8 | `.list`、`.yaml`、`.mrs`、`.qx.list`、`.json`、`.srs` | 仅原有 8 条广告 SDK / 归因域名后缀，独立轻量拦截，不引入大型广告库 |
| [SteamCN.txt](SteamCN.txt) | 20 | `.list`、`.yaml`、`.mrs`、`.qx.list`、`.json`、`.srs` | Steam 中国大陆下载 CDN 与国服直连规则（置于 `Steam` 代理规则之前；保留社区头像 `steamusercontent.com` 与 CM 控制通道 `cm.steampowered.com` 走代理） |
| [OneDrive.txt](OneDrive.txt) | 19 | `.list`、`.yaml`、`.mrs`、`.qx.list`、`.json`、`.srs` | 国际版 OneDrive / SharePoint 代理规则（置于 `Microsoft` 直连规则之前；排除中国区世纪互联 `sharepoint.cn`） |

## 校验约束
- 禁止 `IP-ASN`（避免公有云共享 ASN 误匹配）。
- 禁止重复条目或畸形域名/网段。
- 所有 `IP-CIDR` / `IP-CIDR6` 必须携带 `no-resolve`。
- 启用 `.mrs` 的规则集强制校验为 100% 纯域名（`DOMAIN` / `DOMAIN-SUFFIX`），并通过 `mihomo` / `sing-box` 反向反编译验证零语义损失。
