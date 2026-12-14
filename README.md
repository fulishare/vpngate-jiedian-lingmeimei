# VPN Gate 日韩家宽节点池

从 VPN Gate 公开志愿者节点筛选的 JP+KR 双池，TCP-only，
用 [vpngate-auto-sub](https://github.com/erick-hj010/vpngate-auto-sub) 生成。
GitHub Actions 每 3 天自动刷新，生成失败不提交、保留旧配置。

## 固定订阅链接（把 USER/REPO 换成你的）

直接导入客户端的完整配置：

```text
https://raw.githubusercontent.com/USER/REPO/main/vpngate-jp-kr.yaml
```

与机场合并时，在本地配置里当 proxy-provider 用：

```text
https://raw.githubusercontent.com/USER/REPO/main/vpngate-jp-kr-provider.yaml
```

raw 链接在国内打不开时，可换 jsDelivr（有缓存，更新会慢一些）：

```text
https://cdn.jsdelivr.net/gh/USER/REPO@main/vpngate-jp-kr.yaml
```

## 注意

- 仓库必须公开，客户端才能免登录拉订阅；私有仓库的 raw 链接带临时令牌，会过期。
- 公开仓库等于公开订阅，谁拿到链接谁能用。节点本身来自公开清单，
  但**不要把机场订阅链接、任何密码或令牌提交到这个仓库**。
- 客户端内核需 ≥ Mihomo 1.19.34，否则 OpenVPN 节点导入全红。
- 重要账号、密码、支付不要走志愿者节点；注册登录手动钉一个节点、全程不换。
