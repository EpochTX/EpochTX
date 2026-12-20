# 自定义规则单一事实源（SSOT）

本目录是 `rules/` 下全部跨平台分流规则的**唯一编辑入口**。修改任一 `*.txt` 后，执行 `python tools/build_rules.py`（或推送至 `main` 由 `.github/workflows/build-rules.yml` 自动触发），即可同步编译并校验以下目标格式：

| 源文件 | 规则数 | 输出格式 | 说明 |
| --- | --- | --- | --- |
| [AI.txt](AI.txt) | 174 | `.list`、`.yaml`、`.qx.list`、`.json`、`.srs` | 国际 AI 综合规则（含 WorkOS 登录主机与 2 条 IP-CIDR + 1 条关键词；因非纯域名，故意不生成 `.mrs` 以防语义损失） |
| [Agent.txt](Agent.txt) | 2 | `.list`、`.yaml`、`.mrs`、`.qx.list`、`.json`、`.srs` | Muse / Hark 独立分流 |
| [HKBank.txt](HKBank.txt) | 48 | `.list`、`.yaml`、`.mrs`、`.qx.list`、`.json`、`.srs`、`../HKBank.lsr` | 香港零售与数字银行直连规则 |
| [Direct.txt](Direct.txt) | 1 | `.list`、`.yaml`、`.mrs`、`.qx.list`、`.json`、`.srs` | 自定义直连白名单（置于通用应用与境外规则之前） |
| [AdSDK.txt](AdSDK.txt) | 8 | `.list`、`.yaml`、`.mrs`、`.qx.list`、`.json`、`.srs` | 仅原有 8 条广告 SDK / 归因域名后缀，独立轻量拦截，不引入大型广告库 |

## 校验约束
- 禁止 `IP-ASN`（避免公有云共享 ASN 误匹配）。
- 禁止重复条目或畸形域名/网段。
- 所有 `IP-CIDR` / `IP-CIDR6` 必须携带 `no-resolve`。
- 启用 `.mrs` 的规则集强制校验为 100% 纯域名（`DOMAIN` / `DOMAIN-SUFFIX`），并通过 `mihomo` / `sing-box` 反向反编译验证零语义损失。
