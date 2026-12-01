# 学校邮件定时汇报

一个在个人服务器上运行的邮件摘要项目。Gmail 接收学校邮箱转发的副本，筛选器将其标记为「学校邮件」；程序按标签读取新邮件，过滤部分订阅和安全通知，用 GitHub Copilot CLI 生成中文摘要，并发送到 Gmail、Discord，同时追加到备忘录。

## 工作流程

1. 学校邮箱将邮件自动转发至个人 Gmail，由 Gmail 筛选器添加「学校邮件」标签。
2. 定时任务以香港时间每天 07:30、18:00、22:00 执行。程序根据上次成功处理时间查找新增邮件；首次运行默认回溯 24 小时。
3. 跳过部分订阅、推广和账户安全邮件；筛选并不完美，请定期检查邮箱。
4. 通过本机 Copilot CLI 生成摘要，写入同一份 Markdown 备忘录，再发送邮件并尝试发送 Discord 通知。

## 文件

- `school_digest.py`：读取邮件、生成摘要、写入备忘录、发送邮件及维护进度。
- `gmail_label_check.py`：Gmail OAuth 授权与标签检查。
- `discord_notify.py`：可选的 Discord Webhook 通知。
- `copilot_school_schedule.sh`：定时启动脚本，使用 flock 避免重叠运行。
- `crontab.example`：香港时区定时配置示例。

## 部署概要

需要 Python 3.9 或以上、Gmail API、Google OAuth 桌面应用凭据和可用的 GitHub Copilot CLI。摘要功能依赖 Copilot 账号和其使用条件，不是免费额度保证。

1. 在 `~/.school-mail/` 放置自己的 Google OAuth 客户端文件 `credentials.json`，开启 Gmail API，配置应用及测试用户。
2. 将 Python 文件和启动脚本放入 `~/.school-mail/`。运行 `python3 ~/.school-mail/gmail_label_check.py --authorize-send` 并完成浏览器授权。无图形界面的远程服务器需要将本机 18765 端口通过 SSH 转发到服务器的 127.0.0.1:18765。授权包含 Gmail 读取和发送权限；程序只读取「学校邮件」标签，但 OAuth 权限本身并不限定到单个标签。
3. 安装并登录 Copilot CLI，确认定时任务的运行用户在非交互环境中可以运行 `copilot`。
4. 代码默认将备忘录写入 `/srv/private-notes/data/学校邮件汇报.md`，并将文件属主设为 UID/GID 1000。根据自己的环境修改 `save_to_notes`；目录必须存在且可写。
5. 如需 Discord，私下把 Webhook URL 保存到 `~/.school-mail/discord-webhook`，设置文件权限为 600。切勿将其上传或分享。
6. 根据 `crontab.example` 配置定时任务。脚本固定使用 `/root/.school-mail`，更换用户时需修改路径。

## 使用注意

邮件内容会发送至 Copilot 所使用的服务进行摘要，也会通过配置的邮件和 Discord 目的地发送。只在有权处理这些邮件时使用。程序不读取附件，摘要可能出错，请以原邮件为准。每次最多处理 20 封，超过会报错并保留原进度；运行失败时下次重试可能导致备忘录或通知重复。处理进度是时间戳，因此迟到达或迟打标签的旧邮件可能遗漏。

`credentials.json`、OAuth token、Webhook、进度文件、日志、邮件内容和备忘录都属于私有数据，不应提交到 Git。
