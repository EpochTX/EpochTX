# 自定义直连规则（Direct）

由单一事实源 [`rules/sources/Direct.txt`](../sources/Direct.txt) 自动编译生成，用于需要在通用应用与境外规则之前强制直连的自定义域名。

| 文件 | 适用客户端 | 建议绑定策略 |
| --- | --- | --- |
| [Direct.list](Direct.list) | Surge 6 / Loon / Shadowrocket | `DIRECT` |
| [Direct.mrs](Direct.mrs) / [Direct.yaml](Direct.yaml) | Mihomo / Clash Meta | `DIRECT`（优先 `behavior: domain, format: mrs`） |
| [Direct.srs](Direct.srs) / [Direct.json](Direct.json) | sing-box / NetProxy | `direct` |
| [Direct.qx.list](Direct.qx.list) | Quantumult X | `direct` |
