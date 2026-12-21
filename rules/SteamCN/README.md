# Steam 国内下载 CDN 直连规则（SteamCN）

由单一事实源 [`rules/sources/SteamCN.txt`](../sources/SteamCN.txt) 自动编译生成，用于在通用 `Steam` 代理规则之前放行中国大陆游戏下载 CDN 与国服域名，保证商店/社区/登录走代理、大体积游戏下载满速直连且不消耗机场流量。

| 文件 | 适用客户端 | 建议绑定策略 |
| --- | --- | --- |
| [SteamCN.list](SteamCN.list) | Surge 6 / Loon / Shadowrocket | `DIRECT` |
| [SteamCN.mrs](SteamCN.mrs) / [SteamCN.yaml](SteamCN.yaml) | Mihomo / Clash Meta | `DIRECT`（优先 `behavior: domain, format: mrs`） |
| [SteamCN.srs](SteamCN.srs) / [SteamCN.json](SteamCN.json) | sing-box / NetProxy | `direct` |
| [SteamCN.qx.list](SteamCN.qx.list) | Quantumult X | `direct` |

> **说明**：刻意排除容易遭遇 SNI 干扰的社区资源域名 `steamusercontent.com` 以及部分运营商易丢包的控制通道 `cm.steampowered.com`，使其继续跟随 `Steam` 走代理。
