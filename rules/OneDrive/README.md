# 国际版 OneDrive / SharePoint 代理规则（OneDrive）

由单一事实源 [`rules/sources/OneDrive.txt`](../sources/OneDrive.txt) 自动编译生成，用于在默认直连的 `Microsoft` 规则之前将国际版 OneDrive 个人云盘、分享短链（`1drv.ms`）及国际版 SharePoint 单独分流至代理，同时避免 Windows Update / Office 365 消耗代理流量。

| 文件 | 适用客户端 | 建议绑定策略 |
| --- | --- | --- |
| [OneDrive.list](OneDrive.list) | Surge 6 / Loon / Shadowrocket | `节点选择` |
| [OneDrive.mrs](OneDrive.mrs) / [OneDrive.yaml](OneDrive.yaml) | Mihomo / Clash Meta | `节点选择`（优先 `behavior: domain, format: mrs`） |
| [OneDrive.srs](OneDrive.srs) / [OneDrive.json](OneDrive.json) | sing-box / NetProxy | `节点选择` |
| [OneDrive.qx.list](OneDrive.qx.list) | Quantumult X | `proxy` |

> **说明**：刻意排除中国区世纪互联运维的 `sharepoint.cn`，使其继续留在 `Microsoft` 下直连。
