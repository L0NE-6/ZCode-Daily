<div align="center">

<sub><strong>L0NE-6 · DAILY SIGNAL</strong></sub>

# 🎁 ZCode Daily

**读取 ZCode 国内版与国际版可领套餐，按优先级领取并回显有效期**

> 当前版本：**v1.1.3**（2026-12-29） · 默认客户端版本 4.2.0 · 套餐领取 + 奖励任务中心 + 余额查询

**[简体中文](README.md)** · [English](docs/README.en.md) · [繁體中文](docs/README.zh-Hant.md) · [日本語](docs/README.ja.md) · [한국어](docs/README.ko.md) · [Português (BR)](docs/README.pt-BR.md)

双区域 · 套餐预览 · 优先级领取 · 营销活动 · 账本去重 · 青龙 · Actions

<img src="https://img.shields.io/badge/Version-v1.1.3-2ea44f?style=for-the-badge&logo=github" alt="Version v1.1.3" />
<img src="https://img.shields.io/github/stars/L0NE-6/ZCode-Daily?style=for-the-badge&label=Stars&color=FFC75F&logo=github" alt="Stars" />
<img src="https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.8+" />
<img src="https://img.shields.io/badge/Qinglong-ready-4EAA25?style=for-the-badge" alt="Qinglong" />
<img src="https://img.shields.io/badge/GitHub%20Actions-supported-2088FF?style=for-the-badge&logo=githubactions&logoColor=white" alt="GitHub Actions" />

[边界](#policy) · [速览](#overview) · [协议](#protocol) · [凭据](#credentials) · [快速开始](#quickstart) · [青龙](#qinglong) · [Actions](#actions) · [CLI](#cli) · [结果码](#result-codes) · [成功判据](#success) · [测试](#tests) · [目录](#layout) · [版本](#release) · [赞赏](#donate) · [反馈](#feedback)

</div>

---

<a id="policy"></a>
## 🚫 使用边界

### 🚫 使用边界与转载声明

> [!IMPORTANT]
> **官方版本永久免费。** 未经作者书面许可，禁止付费包装、搬运引流、冒充作者，或使用作者身份与二维码制造官方授权假象。违规内容可能被要求下架；作者可暂停更新、归档或删除仓库及相关 Release。

本项目仓库、脚本、部署说明和 Release 下载始终免费公开。未经作者明确书面许可，禁止将本项目包装为付费资源、内部版、独家版、会员权益、收费课程、付费部署或包更新服务；禁止搬运到其他账号、群组、频道、网盘、电商或付费平台进行涨粉、截流、倒卖和引流；禁止删除作者与版权信息后冒充原创；禁止使用作者昵称、头像、二维码和项目名称制造官方授权假象。

> 如需商业合作、品牌授权、联合分发或使用作者名义提供付费服务，请先取得作者明确书面授权。完整规则、收款码防诈骗说明和违规处理方式见 **[NOTICE.md](NOTICE.md)**。

> 官方仓库和 Release 始终免费。第三方以“下载费 / 激活费 / 内部版 / 代部署 / 会员门槛”等名义收费，均与作者无关，请停止付款并保留证据。

> 对上述违规行为，作者有权要求立即停止传播、删除内容并下架相关商品或页面；并可视情况暂停更新、归档或删除本仓库及相关 Release、向平台投诉或采取进一步必要措施。

---

---

<a id="overview"></a>
## ✨ 30 秒速览

### ✨ 30 秒速览

| 维度 | 说明 |
| :--- | :--- |
| **用途** | 预览并领取 ZCode 国内版或国际版当前可领取的限时套餐。 |
| **输入** | `ZCODE_CN_TOKENS` / `ZCODE_INTL_TOKENS`；按需配置套餐 ID、客户端版本、验证码与激活上报。 |
| **输出** | 双来源套餐、领取结果、套餐有效期、营销回执状态和服务端名额恢复时间。 |
| **部署** | 青龙面板、GitHub Actions，或本地 Python 运行。 |
| **依赖** | Python 3.8+，仅需 `requests`。 |
| **成功判据** | HTTP 200 且业务 `code=0`，回执含套餐对象与有效期；`1003` 表示本期已领取，按成功状态处理。 |

---

<a id="what"></a>
## 🧭 这是什么

### 🎯 核心能力

- 🎁 **双来源按优先级选套餐**：独立读取 billing 与 marketing，按 `plan_id` 合并去重后使用 `priority` 选择，同优先级保留先出现者。
- 🌍 **国内 / 国际分流**：两个脚本分别使用 bigmodel 与 z.ai 账号体系，Token 不通用。
- 🔐 **网页授权登录**：命令行 OAuth 轮询，无需在脚本里输入验证码登录账号。
- 🧭 **默认客户端版本更新**：当前默认 `app_version=4.2.0`；marketing/touch 最低需要 `3.17.1`（低于 `3.18.2` 时投放为空），仍可用 `ZCODE_APP_VERSION` 覆盖。
- 💰 **余额查询**：领取后只读查询 `GET /api/v1/zcode-plan/billing/balance`，汇总进行中套餐的 `remaining_units` 并写入报告；查询失败不影响领取。
- 📣 **激活事件补报**：领取前上报 `app_launch` / `app_daily_active`，失败只记日志，不阻断领取。
- 🧾 **状态语义完整**：`1003` 已领取按成功，`1005` 显示服务端结束时间，`3001` / `3007` 分别提示设备与验证码问题。
- 🎯 **奖励任务中心**：领取后查询 `GET /api/v1/incentive/referral/summary`，汇总新用户任务、邀请任务完成度与奖励发放状态；配置 `ZCODE_INVITE_CODE` 时可自动完成邀请绑定（`POST /api/v1/incentive/referral/bind-code`）。
- 📒 **领取台账去重**：按账号与活动期合并服务端预览和已确认领取事实，保留 90 天；身份变化时隔离旧记录。
- 🕐 **固定北京时间**：日志与套餐时间统一按 UTC+8 展示，不跟随宿主机时区。

---

<a id="protocol"></a>
## 🔁 协议与回读

### 套餐链路

```text
GET  /api/v1/zcode-plan/billing/preview
GET  /api/v1/marketing/touch
POST /api/v1/zcode-plan/billing/claim
```

基址为 `https://zcode.z.ai`。国内版与国际版分别读取独立令牌变量。

### 回读

领取后复查套餐有效期与营销活动位。已确认领取写入 90 天账本，避免同账号重复提交。

### 🔁 领取逻辑

```text
GET  /api/v1/zcode-plan/billing/preview?app_version=...&platform=...
GET  /api/v1/marketing/touch?seq=0
POST /api/v1/event/report          # app_launch / app_daily_active
POST /api/v1/zcode-plan/billing/claim
{"plan_id": "..."}
POST /api/v1/marketing/touch/action
{"campaign_id": "...", "action_type": "confirm"}
```

1. 按账号 JWT 载荷提取用户标识，补报两条激活事件。
2. 独立读取 billing 与 marketing；任一来源失败都不会跳过另一来源。
3. 递归解析营销活动中的 `claim_zcode_plan` 按钮和嵌套 `zcode_plan` 元数据，将 `campaign_id` 关联到套餐。
4. 两来源按 `plan_id` 合并，保留来源和 campaign，再合并本地领取台账。
5. 使用服务端 `starts_at` / `ends_at` 与固定北京时间判断窗口；未来活动等待开窗，已结束活动不领取。
6. 指定 `ZCODE_PLAN_ID` 时优先匹配该套餐；否则选择可领取且未在台账命中的最高 `priority` 套餐。
7. 发起领取；marketing 来源成功或返回 `1003` 后发送 confirm 回执。
8. `--preview` 只预览目标套餐，不发送领取或 confirm 请求。

> 验证码参数不会自动求解。若服务端返回 `3007`，请从浏览器抓取一次 `claim` 请求中的 `X-Aliyun-Captcha-Verify-Param`，填入账号行或 `ZCODE_CAPTCHA_PARAM`。
>
> 台账只记录服务端已经确认的领取结果。文件缺失、损坏或账号身份变化时，不会把旧记录当作新的领取成功。confirm 失败会明确写入结果，但不会推翻已确认的 claim。

---

<a id="credentials"></a>
## 🔑 凭据与账号

| 变量 | 必需 | 说明 |
| :--- | :---: | :--- |
| `ZCODE_CN_TOKENS` | 国内版 | `备注|jwt|device_mid|captcha_param` |
| `ZCODE_INTL_TOKENS` | 国际版 | `备注|jwt|device_mid|captcha_param` |
| `ZCODE_PLAN_ID` | 否 | 强制指定套餐 |
| `ZCODE_APP_VERSION` | 否 | 默认 `4.2.0` |
| `ZCODE_CAPTCHA_PARAM` | 否 | 全局验证码参数 |

验证码参数不会自动求解，缺失时按 `3007` 明确报告。

### 🔐 获取 Token

```bash
python zcode_login.py
python zcode_login.py --region intl
python zcode_login.py --region intl --note 国际主号
python zcode_login.py --no-verify
```

浏览器完成授权后，工具轮询 CLI OAuth 状态并输出一行 `备注|jwt|device_mid`，分别填入 `ZCODE_CN_TOKENS` 或 `ZCODE_INTL_TOKENS`。

| 参数 | 作用 |
| :--- | :--- |
| `--region cn` | 国内版 bigmodel，默认值 |
| `--region intl` | 国际版 z.ai |
| `--note 主号` | 添加账号备注 |
| `--no-verify` | 跳过登录后的套餐列表校验 |

`device_mid` 用于风控关联同一设备。登录工具会生成固定 UUID；若账号行未提供，签到脚本也会为 JWT 生成并保存固定值。

---

<a id="quickstart"></a>
## 🚀 快速开始

### ❓ 常见问题

**提示 `3007` 验证码怎么办？**
从浏览器抓取一次 `claim` 请求中的 `X-Aliyun-Captcha-Verify-Param`，追加到账号行作为第四个字段，或设置 `ZCODE_CAPTCHA_PARAM`。

**国内版 JWT 能用在国际版吗？**
不能。bigmodel 与 z.ai 是不同账号体系，请分别登录并填写对应变量。

**为什么套餐列表为空？**
活动可能未开始或已结束、账号无资格，或客户端版本低于门槛。当前默认版本为 `4.2.0`，marketing/touch 需要 `3.17.1+`（`< 3.18.2` 投放为空），必要时用 `ZCODE_APP_VERSION` 覆盖。脚本会同时查询 billing 与 marketing，并合并本地领取台账；没有任一来源命中时仍按实际查询结果报告。

**`1003` 是失败吗？**
不是。它表示本期已经领取过，脚本按成功状态报告。

---

<a id="qinglong"></a>
## 🐧 青龙面板

### 🚀 青龙部署

1. 安装依赖：`python3 -m pip install -r requirements.txt`。
2. 上传需要的签到脚本到青龙「脚本管理」。
3. 添加国内版和/或国际版账号变量。
4. 用青龙运行器建立定时任务。

```text
# 每天北京时间 08:25，可分别启用
25 8 * * * task zcode_cn_daily.py
25 8 * * * task zcode_intl_daily.py
```

---

<a id="actions"></a>
## ☁️ GitHub Actions

### ☁️ GitHub Actions

1. Fork 或导入仓库到自己的账号。
2. 在 **Settings → Secrets and variables → Actions** 新建 Secrets。
3. 从 **Actions → ZCode Daily → Run workflow** 手动验证。
4. 默认仅手动触发；需要定时时，在 `.github/workflows/daily.yml` 取消 `schedule:` 两行注释。cron 使用 UTC。

| Secret | 必填 | 说明 |
| :--- | :---: | :--- |
| `ZCODE_CN_TOKENS` | 可选 | 只跑国际版时可留空 |
| `ZCODE_INTL_TOKENS` | 可选 | 只跑国内版时可留空 |
| `PUSHPLUS_TOKEN` / `BARK_URL` | 可选 | PushPlus / Bark |
| `WECOM_WEBHOOK` / `DINGTALK_WEBHOOK` / `DINGTALK_SECRET` | 可选 | 企业微信 / 钉钉 |

> 仓库现有 Actions 工作流直接映射账号与推送 Secrets。`ZCODE_PLAN_ID`、`ZCODE_APP_VERSION`、`ZCODE_CAPTCHA_PARAM`、`ZCODE_ACTIVATION`、`ZCODE_MARKETING_RECHECK` 可在青龙或本地环境变量中设置；如要在 Actions 使用，需要同步把变量映射进 workflow。
>
> GitHub Actions runner 没有持久化目录时，领取台账只在当前 job 的 checkout 内有效，不保证跨 job 保留；依赖跨运行去重时，应使用带持久化脚本目录的青龙部署或自行提供持久化存储。

---

<a id="cli"></a>
## ⌨️ CLI 与环境变量

### 🔧 环境变量与参数

多账号使用换行或 `&` 分隔。单条账号使用 `|` 分隔字段，备注中不要包含 `|`。

| 环境变量 | 格式 | 说明 |
| :--- | :--- | :--- |
| `ZCODE_CN_TOKENS` | `jwt\|device_mid` / `备注\|jwt\|device_mid` / `备注\|jwt\|device_mid\|captcha` | 国内版账号 |
| `ZCODE_INTL_TOKENS` | 同上 | 国际版账号 |
| `ZCODE_PLAN_ID` | 套餐 ID | 强制领取指定套餐 |
| `ZCODE_APP_VERSION` | 版本号 | 覆盖默认客户端版本，默认 `4.2.0`；marketing/touch 需要 `3.17.1+` |
| `ZCODE_CAPTCHA_PARAM` | 验证码参数 | 为未单独填写验证码的账号提供全局值 |
| `ZCODE_ACTIVATION` | `1` / `0` | 领取前补报激活事件，默认 `1` |
| `ZCODE_MARKETING_RECHECK` | `1` / `0` | 领取后复查营销活动位，默认 `1` |
| `ZCODE_INVITE_CODE` | 8 位邀请码 | 可选：账号尚未绑定邀请时自动完成 `referral_bind_code` 任务 |
| `ZCODE_INCENTIVE` | `1` / `0` | 领取后查询奖励任务中心，默认 `1` |
| `PUSHPLUS_TOKEN` / `BARK_URL` | Token / URL | 可选推送 |
| `WECOM_WEBHOOK` / `DINGTALK_WEBHOOK` / `DINGTALK_SECRET` | Webhook / 加签密钥 | 可选推送 |
| `QL_URL` / `QL_TOKEN` | 面板地址 / 旧版面板 Token | 可选青龙通知 |

| 参数 | 作用 |
| :--- | :--- |
| `--preview` | 只读预览目标套餐，不领取 |
| `--only 2` | 只跑第 2 个账号 |
| `--no-notify` | 关闭本轮推送 |

#### ADVANCED 环境变量与行为

- `ZCODE_APP_VERSION`：默认 `4.2.0`。`marketing/touch` 在 `3.16.x` 实测返回 0 条，`3.17.1+` 才下发营销套餐，低于 `3.18.2` 时投放为空；低于 `3.17.1` 时脚本会明确跳过营销来源，billing 仍独立查询。
- `ZCODE_MARKETING_RECHECK`：默认 `1`。领取后再次查询 marketing，活动位从 `deliveries` 消失会记为正向证据；该结果只作补充，不替代 claim 返回的领取对象。
- 营销来源：脚本查询 `GET /api/v1/marketing/touch?seq=0`，递归收集 `claim_zcode_plan` 和嵌套 `zcode_plan`，受深度、节点数、活动条数和响应大小限制。
- confirm 回执：仅对带 `campaign_ids` 的 marketing 套餐发送 `POST /api/v1/marketing/touch/action`。回执失败会记录在结果中，但不会把已成功的 claim 或 `1003` 改判失败。
- captcha：领取仍可能需要 `X-Aliyun-Captcha-Verify-Param`。返回 `3007` 时补充账号行第四段或 `ZCODE_CAPTCHA_PARAM`；脚本不会自行伪造验证码。
- 奖励任务中心：`GET /api/v1/incentive/referral/summary` 只读查询，返回 `invitee` / `inviter` 两边的 `tasks`（`key` / `completed`）与 `rewards`（`state` / `progress` / `issued`）；查询失败只忽略，不影响已确认的领取结果。`ZCODE_INVITE_CODE` 仅在该查询显示尚未绑定邀请时发送一次 `bind-code`。

---

<a id="result-codes"></a>
## 🚦 结果码

| 业务码 | 含义 |
| :--- | :--- |
| `1001` | 套餐不存在 |
| `1002` | 活动未开始或已结束 |
| `1003` | 已领过该期 |
| `1004` | 账号或客户端版本不在范围 |
| `1005` | 当日领取次数已用完 |
| `3001` | 请求参数错误 |
| `3007` | 验证码未通过 |
| `401` | 登录失效 |

### ✅ 成功判据与状态码

- 领取成功：HTTP 200、`code=0`，且 `data.plan` 含套餐对象；报告套餐名称与 UTC+8 有效期。
- `1003`：该账号已领取本期套餐，按成功幂等状态处理。
- `1005`：本轮名额或次数已用完；若服务端返回套餐结束时间，会给出下一轮重试不早于该时间。
- `3001`：重点检查 `device_mid`、客户端版本与验证码是否过期。
- `3007`：验证码未通过；补充 `X-Aliyun-Captcha-Verify-Param`。
- 营销 confirm 失败只影响回执状态，不推翻已经成功的 claim 或 `1003`。
- 活动尚未开始时显示服务端 `starts_at` 对应的北京时间；活动已结束时不会发起领取。
- 单一来源失败时会明确标注失败来源，另一来源仍继续处理；两来源均失败且台账无命中时返回明确查询错误。
- 台账命中表示本机记录过已确认领取，可能中性显示“今日已领取”或“当前无新套餐”，不等同于本轮重新领取成功。
- 无套餐且台账无命中时，可能是活动未开始、已结束或账号无资格，脚本按服务端现状报告，不推测成功。

```text
[08:25:01] 👤 [1] 主号  jwt=eyJhbGci****abcd  mid=1111...
[08:25:02]    🎯 目标套餐: Start Plan：额度 1000000 tokens（每日）
[08:25:03]    ✅ 领取成功: Start Plan（2026-10-09 10:00 ~ 2026-10-10 09:59）
```

---

<a id="success"></a>
## ✅ 成功判据

领取响应成功、套餐有效期可回读、且账本记录一致时才算成功；预览模式只展示候选，不宣称领取。

---

<a id="tests"></a>
## 🧪 测试

```powershell
$env:PYTHONUTF8 = "1"
python -m unittest discover -s tests -v
python -m py_compile zcode_cn_daily.py zcode_intl_daily.py zcode_login.py
```

测试覆盖套餐选择、营销活动、账本去重与登录流程。

---

<a id="design"></a>
## 🧱 设计原则

- 国内版与国际版令牌、设备号和账本分离。
- 先预览再领取，按 priority 选择套餐。
- 验证码参数只来自真实请求，不由脚本伪造。
- 领取账本限制保留 90 天并用于幂等保护。

---

<a id="privacy"></a>
## 🔒 隐私与安全

凭据、状态文件、日志与运行缓存都属于账号级数据。仓库和 Issue 中只保留脱敏片段。

### 🗂️ 数据文件与隐私

| 文件 | 内容 | 是否提交 |
| :--- | :--- | :---: |
| `zcode_cn_devices.json` | 国内版账号的固定 `device_mid` | 否，已忽略 |
| `zcode_intl_devices.json` | 国际版账号的固定 `device_mid` | 否，已忽略 |
| `zcode_cn_claim_ledger.json` | 国内版账号领取台账：账号稳定哈希、region、plan_id、claimed_at、expiry | 否，已忽略 |
| `zcode_intl_claim_ledger.json` | 国际版账号领取台账：账号稳定哈希、region、plan_id、claimed_at、expiry | 否，已忽略 |

- 仓库不内置账号、手机号、JWT 或设备标识。
- 凭据由环境变量或 GitHub Secrets 注入。
- 设备文件按 JWT 的哈希索引保存；JWT 本身不应出现在 Issue。
- 领取台账只保存账号稳定哈希、region、plan_id、claimed_at、expiry，不保存 JWT、user_id 或验证码。
- 国内版与国际版使用不同台账文件，不共享领取状态。
- 当前用户标识从 JWT 载荷读取；读取失败时跳过激活补报，不伪造身份。

---

<a id="layout"></a>
## 📁 目录结构

### 📦 文件说明

| 文件 | 用途 |
| :--- | :--- |
| `zcode_login.py` | 国内版 / 国际版网页授权登录 |
| `zcode_cn_daily.py` | 国内版套餐预览与领取 |
| `zcode_intl_daily.py` | 国际版套餐预览与领取 |
| `requirements.txt` | Python 依赖清单 |

---

<a id="release"></a>
## 📦 版本与发布

当前标签为 `v1.1.1`。发布时同步国内版、国际版、登录工具、测试与五语文档。

### 📦 版本与发布

当前 CHANGELOG 记录最新版本为 `v1.1.1`（2026-11-10）。每个版本单独发布 Release，附完整包、脚本单文件与 `SHA256SUMS.txt`。下载页：[Releases](https://github.com/L0NE-6/ZCode-Daily/releases)。

---

<a id="disclaimer"></a>
## ⚠️ 免责声明

仓库内容用于账号持有人维护自身权益。使用前应确认账号、服务条款与所在地规则；作者不对账号限制、接口变化、网络失败或第三方部署造成的损失作出保证。

完整展示与转载规则见 [NOTICE.md](NOTICE.md)。

---

<a id="donate"></a>
## ☕ 赞赏码

### 支持与投喂

如果这个项目节省了你的时间，可以扫码支持维护。赞赏完全自愿，不影响代码、文档与 Issue 处理。

<div align="center">
<table>
<tr>
<td align="center"><strong>微信赞赏码</strong><br /><img src="assets/donate-wechat.png" width="260" alt="微信赞赏码" /></td>
<td align="center"><strong>支付宝赞赏码</strong><br /><img src="assets/donate-alipay.jpg" width="260" alt="支付宝赞赏码" /></td>
</tr>
</table>
</div>

---

<a id="feedback"></a>
## 💬 反馈与 Star History

### 反馈与贡献

- [提交 Issue](https://github.com/L0NE-6/ZCode-Daily/issues)
- [提交 Pull Request](https://github.com/L0NE-6/ZCode-Daily/pulls)
- [查看更新日志](CHANGELOG.md)

反馈请附脱敏日志、复现步骤、运行环境与实际结果。不要贴 Token、Cookie、JWT、手机号或运行状态文件。

<a href="https://star-history.com/#L0NE-6/ZCode-Daily&Date">
  <img src="https://api.star-history.com/svg?repos=L0NE-6/ZCode-Daily&type=Date" alt="ZCode-Daily Star History" />
</a>
