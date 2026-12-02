#!/usr/bin/env python3
"""
Batch updater & validator for Surge .list rule-sets in /Users/Leo_Liu/Leo_Space/Proxyer.
Updates the remaining 18 .list files (AGI.list already updated) and validates all 19 files.
"""

import collections
import glob
import os
import re

BASE_DIR = "/Users/Leo_Liu/Leo_Space/Proxyer"

# ==============================================================================
# 1. Full Rewrites for Compact / Standardized Rule-Sets (10 files)
# ==============================================================================
FULL_FILES = {}

FULL_FILES["OpenAI.list"] = """# ==============================================================================
# NAME: OpenAI, ChatGPT, Sora & Codex Complete Rule-Set (OpenAI.list)
# DESCRIPTION: Covers ChatGPT Web/App, OpenAI API, Codex CLI, Playground,
#              Sora, Realtime API (LiveKit), Auth0, Arkose Labs, Telemetry & ASN.
# UPDATED: 2026-12
# USAGE IN SURGE (Surge.conf):
#   RULE-SET,https://raw.githubusercontent.com/zezetata/Proxyer/master/OpenAI.list,"💬 OpenAI",extended-matching
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. Core OpenAI, ChatGPT & Sora Domains (核心主站、API、静态资源与官方短链)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,openai.com
DOMAIN-SUFFIX,openai.org
DOMAIN-SUFFIX,openai.net
DOMAIN-SUFFIX,openai.ai
DOMAIN-SUFFIX,chatgpt.com
DOMAIN-SUFFIX,chatgpt.ai
DOMAIN-SUFFIX,chat.com
DOMAIN-SUFFIX,ai.com
DOMAIN-SUFFIX,sora.com
DOMAIN-SUFFIX,oaistatic.com
DOMAIN-SUFFIX,oaiusercontent.com

# ------------------------------------------------------------------------------
# 2. Authentication, Bot Challenge & CDN Endpoints (登录鉴权、人机验证与加速网关)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,auth0.com
DOMAIN-SUFFIX,identrust.com
DOMAIN,openai-api.arkoselabs.com
DOMAIN,client-api.arkoselabs.com
DOMAIN,chat.openai.com.cdn.cloudflare.net

# ------------------------------------------------------------------------------
# 3. Realtime Voice, WebSockets & Async Endpoints (实时语音 LiveKit、长连接与 Codex 通道)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,chatgpt-async.com
DOMAIN-SUFFIX,chatgpt.livekit.cloud
DOMAIN-SUFFIX,turn.livekit.cloud
DOMAIN-SUFFIX,host.livekit.cloud

# ------------------------------------------------------------------------------
# 4. Telemetry, Feature Flags & Support Widgets (遥测、特性开关与客户端风控校验)
# ------------------------------------------------------------------------------
DOMAIN,o33249.ingest.sentry.io
DOMAIN,events.statsigapi.net
DOMAIN,config.statsig.com
DOMAIN,featuregates.org
DOMAIN,prodregistryv2.org
DOMAIN,api-iam.intercom.io
DOMAIN,widget.intercom.io
DOMAIN,js.intercomcdn.com

# ------------------------------------------------------------------------------
# 5. Process & Client User-Agent Rules (macOS / Windows 客户端与 CLI 进程匹配)
# 注：默认注释，避免 codex CLI 的本地 localhost / MCP 请求被强制转发至代理
# ------------------------------------------------------------------------------
# USER-AGENT,ChatGPT*
# USER-AGENT,*chatgpt*
# PROCESS-NAME,ChatGPT
# PROCESS-NAME,ChatGPT Helper
# PROCESS-NAME,codex

# ------------------------------------------------------------------------------
# 6. OpenAI Official ASN & Anycast IP Blocks (OpenAI 官方自治系统号与专属 IP 段)
# ------------------------------------------------------------------------------
IP-CIDR,24.199.123.0/24,no-resolve
IP-CIDR,64.23.132.0/24,no-resolve
IP-CIDR,138.199.38.0/24,no-resolve
IP-CIDR,159.223.0.0/16,no-resolve
IP-CIDR6,2a09:f180::/32,no-resolve
IP-ASN,394711,no-resolve
"""

FULL_FILES["Anthropic.list"] = """# ==============================================================================
# NAME: Anthropic & Claude Complete Rule-Set (Anthropic.list)
# DESCRIPTION: Covers Claude Web/Desktop/Mobile, Claude API, Claude Code (CLI),
#              Artifacts & MCP Sandboxes, OAuth, Telemetry/Feature Flags & ASN/IPs.
# UPDATED: 2026-12
# USAGE IN SURGE (Surge.conf):
#   RULE-SET,https://raw.githubusercontent.com/zezetata/Proxyer/master/Anthropic.list,"🤖 Claude",extended-matching
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. Core Anthropic & Claude Domains (核心主站、API、文档平台与短链后缀)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,anthropic.com
DOMAIN-SUFFIX,anthropic.io
DOMAIN-SUFFIX,claude.ai
DOMAIN-SUFFIX,claude.com
DOMAIN-SUFFIX,claude.gg
DOMAIN-SUFFIX,claude.dev
DOMAIN-SUFFIX,clau.de
DOMAIN-SUFFIX,skilljar.com

# ------------------------------------------------------------------------------
# 2. Artifacts, Sandboxes, CDN & MCP Ecosystem (预览沙盒、静态分发与 MCP 协议)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,claudeusercontent.com
DOMAIN-SUFFIX,claudemcpcontent.com
DOMAIN-SUFFIX,modelcontextprotocol.io
DOMAIN,servd-anthropic-website.b-cdn.net

# ------------------------------------------------------------------------------
# 3. Feature Flags, A/B Testing & Telemetry (特性开关、风控校验与遥测接口)
# 注：Claude 客户端与网页端高度依赖 Statsig / GrowthBook 下发功能权限与区域可用性配置，
#     若这些域名直连暴露非支持区 IP，极易触发账号风控或新功能被隐藏。
# ------------------------------------------------------------------------------
DOMAIN,beyond.statsigapi.net
DOMAIN,featureassets.org
DOMAIN,featuregates.org
DOMAIN,prodregistryv2.org
DOMAIN,cdn.growthbook.io
DOMAIN,cdn.usefathom.com
DOMAIN,o1158394.ingest.us.sentry.io

# ------------------------------------------------------------------------------
# 4. Customer Support & Payment Auth Widget (内置客服组件与验证关联域名)
# ------------------------------------------------------------------------------
DOMAIN,widget.intercom.io
DOMAIN,api-iam.intercom.io
DOMAIN,js.intercomcdn.com

# ------------------------------------------------------------------------------
# 5. Process & Client User-Agent Rules (macOS / iOS 客户端与 Claude Code CLI 进程匹配)
# 注：默认注释，避免 claude CLI 的本地 localhost / MCP 请求被强制转发至代理
# ------------------------------------------------------------------------------
# USER-AGENT,Claude*
# USER-AGENT,*claude*
# PROCESS-NAME,Claude
# PROCESS-NAME,Claude Helper
# PROCESS-NAME,claude

# ------------------------------------------------------------------------------
# 6. Anthropic Official ASN & Anycast IP Blocks (Anthropic 官方自治系统号与专属 IP 段)
# ------------------------------------------------------------------------------
IP-CIDR,160.79.104.0/21,no-resolve
IP-CIDR6,2607:6bc0::/48,no-resolve
IP-ASN,399358,no-resolve
"""

FULL_FILES["HuggingFace.list"] = """# ==============================================================================
# NAME: Hugging Face Complete Ecosystem Rule-Set (HuggingFace.list)
# DESCRIPTION: Covers Hugging Face Hub, Git LFS & Xet Storage CDNs (cas-bridge),
#              Spaces (*.hf.space), Inference Endpoints, Gradio, Argilla & CLI.
#              Strictly excludes domestic mirrors (e.g., hf-mirror.com).
# UPDATED: 2026-12
# USAGE IN SURGE (Surge.conf):
#   RULE-SET,https://raw.githubusercontent.com/zezetata/Proxyer/master/HuggingFace.list,"🤗 HuggingFace",extended-matching
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. Hugging Face Core & Shortener Domains (核心主站、短链与品牌域)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,huggingface.co
DOMAIN-SUFFIX,huggingface.com
DOMAIN-SUFFIX,huggingface.tech
DOMAIN-SUFFIX,huggingface.org
DOMAIN-SUFFIX,hf.co

# ------------------------------------------------------------------------------
# 2. Model Weights, Datasets, Git LFS & Xet Storage CDNs (大模型权重与数据集高速下载网关)
# 极其重要：通过 git-lfs / huggingface-cli / hf_transfer 拉取数十 GB 的 safetensors/gguf 模型时，
#           302 重定向后的真实大文件流量走的是 Xet (xethub / cas-bridge) 与 LFS CDN 边缘域名。
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,xethub.com
DOMAIN-SUFFIX,xetdata.com

# ------------------------------------------------------------------------------
# 3. Hugging Face Spaces, Inference API & Endpoints (在线 AI 应用容器与推理端点)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,hf.space
DOMAIN-SUFFIX,huggingface.space
DOMAIN-SUFFIX,huggingface.cloud

# ------------------------------------------------------------------------------
# 4. Gradio, Argilla, LeRobot & Acquired Ecosystem (Gradio 交互界面、隧道与收购项目)
# 注：本地运行 Gradio 开启 share=True 时依赖 gradio.live 建立 FRP 隧道
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,gradio.app
DOMAIN-SUFFIX,gradio.live
DOMAIN-SUFFIX,gradio.dev
DOMAIN-SUFFIX,argilla.io
DOMAIN-SUFFIX,pollen-robotics.com
DOMAIN-SUFFIX,lerobot.org

# ------------------------------------------------------------------------------
# 5. Process & Client User-Agent Rules (命令行下载工具与 Python SDK 标识匹配)
# ------------------------------------------------------------------------------
USER-AGENT,huggingface-cli*
USER-AGENT,*huggingface_hub*
USER-AGENT,*hf_hub*
USER-AGENT,*hf_transfer*
USER-AGENT,*datasets/*
USER-AGENT,*transformers/*
PROCESS-NAME,huggingface-cli
PROCESS-NAME,hf
"""

FULL_FILES["X.list"] = """# ==============================================================================
# NAME: X, xAI (Grok), Cursor & SpaceX Complete Rule-Set (X.list)
# DESCRIPTION: Covers X (Twitter), xAI & Grok / Grok Build, Cursor AI IDE,
#              SpaceX & Starlink, Media CDNs, Client Processes & Official ASNs.
# UPDATED: 2026-12
# USAGE IN SURGE (Surge.conf):
#   RULE-SET,https://raw.githubusercontent.com/zezetata/Proxyer/master/X.list,"✖️ X",extended-matching
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. xAI & Grok Ecosystem (xAI 官方平台、Grok 网页/客户端、资源站与 API 接口)
# 注：Grok 独立站与 API 对部分地区有严格校验，建议指向美国固定节点
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,x.ai
DOMAIN-SUFFIX,xai.com
DOMAIN-SUFFIX,grok.com
DOMAIN-SUFFIX,grokusercontent.com

# ------------------------------------------------------------------------------
# 2. Cursor AI IDE & Anysphere Ecosystem (Cursor 编辑器、Tab 补全、Agent 与插件市场)
# 注：Cursor 的 AI 对话与 Tab 实时补全走 api2/api3/repo42 等高并发 HTTP/2 流，
#     且其内置插件市场依赖 open-vsx.org，统一纳入可彻底解决补全断流与插件下载超时。
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,cursor.com
DOMAIN-SUFFIX,cursor.sh
DOMAIN-SUFFIX,cursorapi.com
DOMAIN-SUFFIX,cursor-cdn.com
DOMAIN-SUFFIX,cursor.directory
DOMAIN-SUFFIX,anysphere.inc
DOMAIN-SUFFIX,anysphere.co
DOMAIN-SUFFIX,todesktop.com
DOMAIN-SUFFIX,open-vsx.org

# ------------------------------------------------------------------------------
# 3. X (Twitter) Core, Shorteners & Media CDN (X 社交主站、短链、音视频流与图床)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,x.com
DOMAIN-SUFFIX,xcorp.com
DOMAIN-SUFFIX,xpayments.com
DOMAIN-SUFFIX,twitter.com
DOMAIN-SUFFIX,t.co
DOMAIN-SUFFIX,twimg.com
DOMAIN-SUFFIX,twitpic.com
DOMAIN-SUFFIX,twitter.co
DOMAIN-SUFFIX,twitter.jp
DOMAIN-SUFFIX,twitterinc.com
DOMAIN-SUFFIX,twitteroauth.com
DOMAIN-SUFFIX,twitterstat.us
DOMAIN-SUFFIX,twttr.com
DOMAIN-SUFFIX,twttr.net
DOMAIN-SUFFIX,twvid.com
DOMAIN-SUFFIX,vine.co
DOMAIN-SUFFIX,periscope.tv
DOMAIN-SUFFIX,pscp.tv
DOMAIN-SUFFIX,ads-twitter.com
DOMAIN-SUFFIX,cms-twdigitalassets.com
DOMAIN-SUFFIX,tellapart.com
DOMAIN-SUFFIX,tweetdeck.com
DOMAIN-KEYWORD,twitter

# ------------------------------------------------------------------------------
# 4. SpaceX & Starlink Ecosystem (SpaceX 官网、星链控制面板、遥测与客户门户)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,spacex.com
DOMAIN-SUFFIX,starlink.com
DOMAIN-SUFFIX,starlink.net
DOMAIN-SUFFIX,starlink.sx
DOMAIN-SUFFIX,starlinkisp.net

# ------------------------------------------------------------------------------
# 5. Process & Client User-Agent Rules (macOS / iOS 客户端、Grok 与 Cursor 进程匹配)
# ------------------------------------------------------------------------------
PROCESS-NAME,Cursor
PROCESS-NAME,Cursor Helper
PROCESS-NAME,Cursor Helper (Renderer)
PROCESS-NAME,Cursor Helper (Plugin)
PROCESS-NAME,cursor
USER-AGENT,Grok*
USER-AGENT,*Grok*
USER-AGENT,Cursor*
USER-AGENT,Twitter*
USER-AGENT,TwitterAndroid*
USER-AGENT,com.atebits.Tweetie2*
USER-AGENT,Starlink*

# ------------------------------------------------------------------------------
# 6. Official ASNs & Core Anycast IP Blocks (X / SpaceX 官方自治系统号与核心 IP 段)
# 注：用于兜底 X 语音空间 (Spaces)、直播流媒体以及未走域名的客户端长连接请求
# ------------------------------------------------------------------------------
IP-CIDR,69.195.160.0/19,no-resolve
IP-CIDR,104.244.40.0/21,no-resolve
IP-CIDR,185.45.4.0/22,no-resolve
IP-CIDR,192.133.76.0/22,no-resolve
IP-CIDR,199.16.156.0/22,no-resolve
IP-CIDR,199.59.148.0/22,no-resolve
IP-CIDR,199.96.56.0/21,no-resolve
IP-CIDR,202.160.128.0/22,no-resolve
IP-CIDR,209.237.192.0/19,no-resolve
IP-CIDR6,2620:101:8000::/40,no-resolve
IP-CIDR6,2a01:b740::/32,no-resolve
IP-ASN,13414,no-resolve
IP-ASN,35995,no-resolve
IP-ASN,63179,no-resolve
IP-ASN,14593,no-resolve
IP-ASN,27277,no-resolve
"""

FULL_FILES["Cloudflare.list"] = """# ==============================================================================
# NAME: Cloudflare Complete Ecosystem Rule-Set (Cloudflare.list)
# DESCRIPTION: Covers Cloudflare Dashboard/API, WARP+, 1.1.1.1, Zero Trust /
#              Access, Tunnel, Workers / Pages (*.pages.dev), R2, Turnstile & ASN.
# UPDATED: 2026-12
# USAGE IN SURGE (Surge.conf):
#   RULE-SET,https://raw.githubusercontent.com/zezetata/Proxyer/master/Cloudflare.list,"☁️ Cloudflare",extended-matching
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. Cloudflare Brand Exclusive TLDs (Cloudflare 品牌专属顶级域名后缀)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,cloudflare
DOMAIN-SUFFIX,cloudflareaccess
DOMAIN-SUFFIX,cloudflareclient
DOMAIN-SUFFIX,cloudflaressl
DOMAIN-SUFFIX,cloudflarestatus

# ------------------------------------------------------------------------------
# 2. Core Dashboard, Account, Stream & API (核心控制台、API、音视频流与研究)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,cloudflare.com
DOMAIN-SUFFIX,cloudflare.net
DOMAIN-SUFFIX,cloudflare.org
DOMAIN-SUFFIX,cloudflare.tv
DOMAIN-SUFFIX,cloudflare.dev
DOMAIN-SUFFIX,cloudflareapps.com
DOMAIN-SUFFIX,cloudflareinsights.com
DOMAIN-SUFFIX,cloudflarestream.com
DOMAIN-SUFFIX,cloudflareresearch.com
DOMAIN-SUFFIX,videodelivery.net
DOMAIN-SUFFIX,every1dns.net

# ------------------------------------------------------------------------------
# 3. WARP+, 1.1.1.1 DNS, Zero Trust & Cloudflare Tunnel (WARP、零信任与内网穿透)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,one.one
DOMAIN-SUFFIX,one.one.one.one
DOMAIN-SUFFIX,warp.plus
DOMAIN-SUFFIX,cloudflarewarp.com
DOMAIN-SUFFIX,cloudflare-dns.com
DOMAIN-SUFFIX,cloudflare-ech.com
DOMAIN-SUFFIX,cloudflare-quic.com
DOMAIN-SUFFIX,cloudflareaccess.com
DOMAIN-SUFFIX,cloudflareclient.com
DOMAIN-SUFFIX,cfargotunnel.com
DOMAIN-SUFFIX,cftunnel.com
DOMAIN-SUFFIX,trycloudflare.com
DOMAIN-SUFFIX,argotunnel.com
DOMAIN,dns.cloudflare.com

# ------------------------------------------------------------------------------
# 4. Workers, Pages, R2, KV & Serverless Infra (无服务器计算、静态托管与边缘存储)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,workers.dev
DOMAIN-SUFFIX,pages.dev
DOMAIN-SUFFIX,pages.app
DOMAIN-SUFFIX,r2.dev
DOMAIN-SUFFIX,cloudflarestorage.com
DOMAIN-SUFFIX,cfdata.org

# ------------------------------------------------------------------------------
# 5. Security, Turnstile, Captcha & CDN Services (Web 盾、人机验证与全球 CDN)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,turnstile.com
DOMAIN-SUFFIX,cloudflare-ipfs.com
DOMAIN-SUFFIX,cf-ipfs.com
DOMAIN-SUFFIX,cf-ip.com
DOMAIN-SUFFIX,cf-ns.com
DOMAIN-SUFFIX,imagedelivery.net

# ------------------------------------------------------------------------------
# 6. Process & Client User-Agent Rules (macOS / iOS 客户端与 WARP 进程匹配)
# ------------------------------------------------------------------------------
USER-AGENT,Cloudflare*
USER-AGENT,WARP*
USER-AGENT,*CloudflareWARP*
PROCESS-NAME,Cloudflare WARP
PROCESS-NAME,CloudflareWARP
PROCESS-NAME,warp-cli

# ------------------------------------------------------------------------------
# 7. Cloudflare Official ASNs & Complete Anycast IP Blocks (官方自治系统号与完整 IP 段)
# ------------------------------------------------------------------------------
IP-CIDR,1.1.1.1/32,no-resolve
IP-CIDR,1.0.0.1/32,no-resolve
IP-CIDR,103.21.244.0/22,no-resolve
IP-CIDR,103.22.200.0/22,no-resolve
IP-CIDR,103.31.4.0/22,no-resolve
IP-CIDR,104.16.0.0/13,no-resolve
IP-CIDR,104.24.0.0/14,no-resolve
IP-CIDR,108.162.192.0/18,no-resolve
IP-CIDR,131.0.72.0/22,no-resolve
IP-CIDR,141.101.64.0/18,no-resolve
IP-CIDR,162.158.0.0/15,no-resolve
IP-CIDR,172.64.0.0/13,no-resolve
IP-CIDR,173.245.48.0/20,no-resolve
IP-CIDR,188.114.96.0/20,no-resolve
IP-CIDR,190.93.240.0/20,no-resolve
IP-CIDR,197.234.240.0/22,no-resolve
IP-CIDR,198.41.128.0/17,no-resolve
IP-CIDR6,2400:cb00::/32,no-resolve
IP-CIDR6,2405:8100::/32,no-resolve
IP-CIDR6,2405:b500::/32,no-resolve
IP-CIDR6,2606:4700::/32,no-resolve
IP-CIDR6,2803:f800::/32,no-resolve
IP-CIDR6,2a06:98c0::/29,no-resolve
IP-CIDR6,2c0f:f248::/32,no-resolve
IP-ASN,13335,no-resolve
"""

FULL_FILES["Discord.list"] = """# ==============================================================================
# NAME: Discord Complete Ecosystem Rule-Set (Discord.list)
# DESCRIPTION: Covers Discord Core, Voice/Media RTC Servers, CDN & Attachments,
#              Game SDKs, Bot Webhooks, Telemetry/Analytics & Official ASNs.
# UPDATED: 2026-12
# USAGE IN SURGE (Surge.conf):
#   RULE-SET,https://raw.githubusercontent.com/zezetata/Proxyer/master/Discord.list,"🎮 Discord",extended-matching
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. Domain Suffixes (品牌专属、核心服务、CDN 与周边服务域名后缀)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,airhorn.solutions
DOMAIN-SUFFIX,airhornbot.com
DOMAIN-SUFFIX,bigbeans.solutions
DOMAIN-SUFFIX,dis.gd
DOMAIN-SUFFIX,discord
DOMAIN-SUFFIX,discord-activities.com
DOMAIN-SUFFIX,discord-analytics.com
DOMAIN-SUFFIX,discord.app
DOMAIN-SUFFIX,discord.channels
DOMAIN-SUFFIX,discord.co
DOMAIN-SUFFIX,discord.com
DOMAIN-SUFFIX,discord.design
DOMAIN-SUFFIX,discord.dev
DOMAIN-SUFFIX,discord.gg
DOMAIN-SUFFIX,discord.gift
DOMAIN-SUFFIX,discord.gifts
DOMAIN-SUFFIX,discord.media
DOMAIN-SUFFIX,discord.net
DOMAIN-SUFFIX,discord.new
DOMAIN-SUFFIX,discord.status
DOMAIN-SUFFIX,discord.store
DOMAIN-SUFFIX,discord.tools
DOMAIN-SUFFIX,discordactivities.com
DOMAIN-SUFFIX,discordapp.com
DOMAIN-SUFFIX,discordapp.io
DOMAIN-SUFFIX,discordapp.net
DOMAIN-SUFFIX,discordapp.page.link
DOMAIN-SUFFIX,discordcdn.com
DOMAIN-SUFFIX,discordmerch.com
DOMAIN-SUFFIX,discordpartygames.com
DOMAIN-SUFFIX,discordsays.com
DOMAIN-SUFFIX,discordstatus.com
DOMAIN-SUFFIX,disboard.org
DOMAIN-SUFFIX,hammerandchisel.ssl.zendesk.com
DOMAIN-SUFFIX,watchanimeattheoffice.com

# ------------------------------------------------------------------------------
# 2. Exact Third-Party Storage & Attachments Endpoints (第三方存储与附件直连域名)
# ------------------------------------------------------------------------------
DOMAIN,discord-attachments-uploads-prd.storage.googleapis.com

# ------------------------------------------------------------------------------
# 3. Process & Client User-Agent Rules (macOS / iOS / Windows 客户端进程与 UA 识别)
# ------------------------------------------------------------------------------
USER-AGENT,Discord*
USER-AGENT,*Discord*
PROCESS-NAME,Discord
PROCESS-NAME,Discord Helper
PROCESS-NAME,Discord Helper (Renderer)
PROCESS-NAME,Discord Helper (GPU)

# ------------------------------------------------------------------------------
# 4. Discord Official ASNs & Voice RTC IP Blocks (官方自治系统号与语音媒体 IP 段)
# 注：已移除此前过宽的 GCP 公共段 (34.0.0.0/9, 35.184.0.0/13)，避免误伤非 Discord 流量；
#     保留 Discord 专属语音/媒体段 66.22.192.0/18 (i3D.net 托管) 及官方 ASN。
# ------------------------------------------------------------------------------
IP-CIDR,66.22.192.0/18,no-resolve
IP-CIDR6,2602:fbaf::/32,no-resolve
IP-ASN,14757,no-resolve
IP-ASN,25838,no-resolve
"""

FULL_FILES["Telegram.list"] = """# ==============================================================================
# NAME: Telegram Complete Ecosystem Rule-Set (Telegram.list)
# DESCRIPTION: Covers Telegram Core, MTProto Data Centers (DC1-DC5), Web/Clients,
#              Media CDNs, Telegraph, Fragment/TON Ecosystem, Processes & ASNs.
# UPDATED: 2026-12
# USAGE IN SURGE (Surge.conf):
#   RULE-SET,https://raw.githubusercontent.com/zezetata/Proxyer/master/Telegram.list,"✈️ Telegram",extended-matching
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. Telegram Core, Shorteners & Web Clients (核心主站、短链、网页版与内嵌预览)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,telegram.org
DOMAIN-SUFFIX,telegram.me
DOMAIN-SUFFIX,telegram.dog
DOMAIN-SUFFIX,telegram.space
DOMAIN-SUFFIX,t.me
DOMAIN-SUFFIX,tg.me
DOMAIN-SUFFIX,tx.me
DOMAIN-SUFFIX,tdesktop.com
DOMAIN-SUFFIX,tg.dev
DOMAIN-SUFFIX,contest.com

# ------------------------------------------------------------------------------
# 2. Telegram Media CDNs & Telescope Video (图片、大文件、贴纸与圆形视频流分发 CDN)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,cdn-telegram.org
DOMAIN-SUFFIX,telegram-cdn.org
DOMAIN-SUFFIX,telesco.pe
DOMAIN-SUFFIX,stel.com
DOMAIN-KEYWORD,telegram

# ------------------------------------------------------------------------------
# 3. Telegraph Publishing & Instant View (Telegraph 匿名长文发布与即时预览服务)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,telegra.ph
DOMAIN-SUFFIX,legra.ph
DOMAIN-SUFFIX,graph.org

# ------------------------------------------------------------------------------
# 4. Fragment, Username/Number Auctions, Ads & TON Ecosystem (拍卖平台、钱包与小程序)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,fragment.com
DOMAIN-SUFFIX,comments.app
DOMAIN-SUFFIX,quiz.directory
DOMAIN-SUFFIX,ton.org
DOMAIN-SUFFIX,ton.app
DOMAIN-SUFFIX,toncoin.org
DOMAIN-SUFFIX,wallet.tg
DOMAIN-SUFFIX,tonkeeper.com

# ------------------------------------------------------------------------------
# 5. Popular Third-Party Telegram Clients (主流第三方客户端更新与云配同步域名)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,nicegram.app
DOMAIN-SUFFIX,swiftgram.app
DOMAIN-SUFFIX,ayugram.one
DOMAIN-SUFFIX,nekogram.com
DOMAIN-SUFFIX,plusmessenger.org
DOMAIN-SUFFIX,ime.im

# ------------------------------------------------------------------------------
# 6. Process & Client User-Agent Rules (macOS / iOS / 跨平台客户端进程与 UA 匹配)
# ------------------------------------------------------------------------------
USER-AGENT,Telegram*
USER-AGENT,Nicegram*
USER-AGENT,Swiftgram*
USER-AGENT,Turrit*
USER-AGENT,Nekogram*
PROCESS-NAME,Telegram
PROCESS-NAME,Telegram Desktop
PROCESS-NAME,TelegramLite
PROCESS-NAME,Swiftgram
PROCESS-NAME,Nicegram
PROCESS-NAME,AyuGram

# ------------------------------------------------------------------------------
# 7. Telegram MTProto Data Centers (DC1 - DC5) Core IPv4 & IPv6 Blocks (完整核心 IP 段)
# 极其重要：Telegram 客户端绝大部分聊天、图片、语音通话直接通过 MTProto 协议连接裸 IP，
#           不发起任何 DNS 域名请求，以下为官方全量 DC1-DC5 IPv4/IPv6 段。
# ------------------------------------------------------------------------------
IP-CIDR,91.105.192.0/23,no-resolve
IP-CIDR,91.108.4.0/22,no-resolve
IP-CIDR,91.108.8.0/22,no-resolve
IP-CIDR,91.108.12.0/22,no-resolve
IP-CIDR,91.108.16.0/22,no-resolve
IP-CIDR,91.108.20.0/22,no-resolve
IP-CIDR,91.108.56.0/22,no-resolve
IP-CIDR,95.161.64.0/20,no-resolve
IP-CIDR,109.239.140.0/24,no-resolve
IP-CIDR,139.59.210.98/32,no-resolve
IP-CIDR,149.154.160.0/20,no-resolve
IP-CIDR,185.76.151.0/24,no-resolve
IP-CIDR,196.55.216.167/32,no-resolve
IP-CIDR,205.172.60.0/22,no-resolve
IP-CIDR6,2001:67c:4e8::/48,no-resolve
IP-CIDR6,2001:b28:f23c::/47,no-resolve
IP-CIDR6,2001:b28:f23f::/48,no-resolve
IP-CIDR6,2a0a:f280::/32,no-resolve

# ------------------------------------------------------------------------------
# 8. Telegram Official ASNs (Telegram 全球五大官方自治系统号兜底)
# ------------------------------------------------------------------------------
IP-ASN,62041,no-resolve
IP-ASN,62014,no-resolve
IP-ASN,59930,no-resolve
IP-ASN,44907,no-resolve
IP-ASN,211157,no-resolve
"""

FULL_FILES["AppleNews+.list"] = """# ==============================================================================
# NAME: Apple News & Apple News+ Complete Rule-Set (AppleNews+.list)
# DESCRIPTION: Covers Apple News, Apple News+ Audio/Magazines, Sports Events,
#              Puzzles, Region Configuration, iCloud Gateway & Client Processes.
# UPDATED: 2026-12
# USAGE IN SURGE (Surge.conf):
#   RULE-SET,https://raw.githubusercontent.com/zezetata/Proxyer/master/AppleNews+.list,"📰 Apple News+",extended-matching
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. Core Apple News & News+ Endpoints (新闻主站、内容分发、音频与订阅配置)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,apple.news
DOMAIN-SUFFIX,ls.apple.com
DOMAIN,news.apple.com
DOMAIN,news-assets.apple.com
DOMAIN,news-client.apple.com
DOMAIN,news-client-search.apple.com
DOMAIN,news-edge.apple.com
DOMAIN,news-events.apple.com
DOMAIN,news-sports-events.apple.com
DOMAIN,news-todayconfig-edge.apple.com
DOMAIN,newsletter-edge.apple.com
DOMAIN,apple.comscoreresearch.com

# ------------------------------------------------------------------------------
# 2. Region Detection, Store Bag & iCloud Sync (地区校验与 iCloud 同步接口)
# ------------------------------------------------------------------------------
DOMAIN,bag.itunes.apple.com
DOMAIN,fpinit.itunes.apple.com
DOMAIN,gateway.icloud.com

# ------------------------------------------------------------------------------
# 3. Audio Narratives, User-Agent & Process Rules (有声新闻、UA 与进程匹配)
# ------------------------------------------------------------------------------
URL-REGEX,^https?:\\/\\/news-assets\\.apple\\.com\\/(audio-narrative|podcast\\/audio)\\/.*
USER-AGENT,News*
USER-AGENT,AppleNews*
USER-AGENT,com.apple.news*
PROCESS-NAME,News
"""

FULL_FILES["Samsung.list"] = """# ==============================================================================
# NAME: Samsung Complete Ecosystem Rule-Set (Samsung.list)
# DESCRIPTION: Covers Samsung Core, Account/Cloud, Galaxy Store, OTA/Knox,
#              Bixby/Galaxy AI, SmartThings IoT, Samsung Pay/Wallet & Official ASNs.
# UPDATED: 2026-12
# USAGE IN SURGE (Surge.conf):
#   RULE-SET,https://raw.githubusercontent.com/zezetata/Proxyer/master/Samsung.list,"📱 Samsung",extended-matching
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. Samsung Brand TLDs & Core Domains (三星品牌顶级域与核心主站)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,samsung
DOMAIN-SUFFIX,xn--cg4bki
DOMAIN-SUFFIX,samsung.com
DOMAIN-SUFFIX,samsung.com.cn
DOMAIN-SUFFIX,samsung.com.hk
DOMAIN-SUFFIX,samsung.com.tw
DOMAIN-SUFFIX,samsung.net
DOMAIN-SUFFIX,samsung.co.kr
DOMAIN-SUFFIX,samsungcn.com
DOMAIN-SUFFIX,samsungusa.com
DOMAIN-SUFFIX,samsungelectronics.com
DOMAIN-SUFFIX,samsungmobile.com

# ------------------------------------------------------------------------------
# 2. Account, Cloud, Find & Pass (三星账户、云同步、查找设备与密码管理)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,samsungcloud.com
DOMAIN-SUFFIX,samsungcloudcdn.com
DOMAIN-SUFFIX,samsungcloudplatform.com
DOMAIN-SUFFIX,samsungcloudsolution.com
DOMAIN-SUFFIX,samsungcloudsolution.net
DOMAIN-SUFFIX,samsungcloud.tv
DOMAIN-SUFFIX,samsungosp.com
DOMAIN-SUFFIX,samsungpass.com
DOMAIN-SUFFIX,samsungdive.com

# ------------------------------------------------------------------------------
# 3. Galaxy Store, Themes, TV Plus & Content (应用商店、主题、流媒体与游戏)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,galaxy.store
DOMAIN-SUFFIX,samsungapps.com
DOMAIN-SUFFIX,galaxyapps.com
DOMAIN-SUFFIX,galaxystore.com
DOMAIN-SUFFIX,samsunggalaxystore.com
DOMAIN-SUFFIX,samsungthemes.com
DOMAIN-SUFFIX,samsungmembers.com
DOMAIN-SUFFIX,samsungnews.com
DOMAIN-SUFFIX,samsungtvplus.com
DOMAIN-SUFFIX,samsungvideohub.com
DOMAIN-SUFFIX,samsungmusic.com
DOMAIN-SUFFIX,samsunggame.com
DOMAIN-SUFFIX,samsungads.com
DOMAIN-SUFFIX,samsungadhub.com
DOMAIN-SUFFIX,samsungacr.com

# ------------------------------------------------------------------------------
# 4. System OTA, Knox Security & Push Services (系统更新、安全与底层推送)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,samsungotn.net
DOMAIN-SUFFIX,ospserver.net
DOMAIN-SUFFIX,samsungknox.com
DOMAIN-SUFFIX,secb2b.com
DOMAIN-SUFFIX,secb2b.com.cn
DOMAIN-SUFFIX,samsungdm.com
DOMAIN-SUFFIX,samsungpush.com

# ------------------------------------------------------------------------------
# 5. Galaxy AI, Bixby, Health, SmartThings, Wallet & DeX (AI、物联网与支付生态)
# ------------------------------------------------------------------------------
DOMAIN-SUFFIX,samsungai.com
DOMAIN-SUFFIX,bixby.com
DOMAIN-SUFFIX,samsungbixby.com
DOMAIN-SUFFIX,samsunghealth.com
DOMAIN-SUFFIX,smartthings.com
DOMAIN-SUFFIX,smartthings.net
DOMAIN-SUFFIX,smartthingsgslb.com
DOMAIN-SUFFIX,st-av.net
DOMAIN-SUFFIX,samsungiotcloud.com
DOMAIN-SUFFIX,samsungiot.net
DOMAIN-SUFFIX,samsungconnect.com
DOMAIN-SUFFIX,samsungpay.com
DOMAIN-SUFFIX,samsungwallet.com
DOMAIN-SUFFIX,samsungcheckout.com
DOMAIN-SUFFIX,samsungcard.com
DOMAIN-SUFFIX,samsungdex.com
DOMAIN-SUFFIX,samsungsds.com
DOMAIN-SUFFIX,samsungdisplay.com
DOMAIN-SUFFIX,samsungsem.com
DOMAIN-SUFFIX,samsungresearch.com

# ------------------------------------------------------------------------------
# 6. Keyword Fallback & Official ASNs (关键字兜底与三星官方自治系统号)
# ------------------------------------------------------------------------------
DOMAIN-KEYWORD,samsung
IP-ASN,23520,no-resolve
IP-ASN,38092,no-resolve
"""

# ==============================================================================
# 2. In-Place Patchers for Large Curated Rule-Sets (9 files incl. PayPal.list)
# ==============================================================================

def clean_and_patch(
    filename,
    add_blocks=None,
    remove_norms=None,
    replace_map=None,
    strip_cn_redundant=False,
    prepend_header=None,
):
    """Sanitize syntax, deduplicate, remove conflicts/typos, and append new blocks."""
    path = os.path.join(BASE_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    remove_norms = {r.lower() for r in (remove_norms or set())}
    replace_map = {k.lower(): v for k, v in (replace_map or {}).items()}

    out_lines = []
    seen = set()

    if prepend_header and not (lines and lines[0].startswith("# ====")):
        out_lines.extend(prepend_header.strip().splitlines())
        out_lines.append("")

    for line in lines:
        raw = line.rstrip()
        s = raw.strip()

        # Update UPDATED date in header
        if s.startswith("# UPDATED:"):
            out_lines.append("# UPDATED: 2026-12")
            continue

        if not s or s.startswith("#"):
            out_lines.append(raw)
            continue

        # Fix spaces near commas (e.g., "DOMAIN-SUFFIX, foo.com")
        parts = [p.strip() for p in s.split(",")]
        rule_type = parts[0].upper()
        if rule_type in ("DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD"):
            parts[1] = parts[1].lower()
        fixed = ",".join(parts)
        norm = fixed.lower()

        if norm in replace_map:
            fixed = replace_map[norm]
            norm = fixed.lower()

        if norm in remove_norms:
            continue

        # For China.list: drop redundant *.cn / *.com.cn DOMAIN-SUFFIX since DOMAIN-SUFFIX,cn exists
        if strip_cn_redundant and rule_type == "DOMAIN-SUFFIX" and parts[1].endswith(".cn"):
            continue

        if norm in seen:
            continue
        seen.add(norm)
        out_lines.append(fixed)

    # Append new categorized blocks (deduplicated against existing rules)
    for header_comment, rules in (add_blocks or []):
        new_rules = []
        for r in rules:
            norm = r.strip().lower()
            if norm not in seen:
                seen.add(norm)
                new_rules.append(r.strip())
        if new_rules:
            if out_lines and out_lines[-1].strip() != "":
                out_lines.append("")
            out_lines.extend(header_comment.strip().splitlines())
            out_lines.extend(new_rules)

    content = "\n".join(out_lines).rstrip() + "\n"
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return len(seen)


def main():
    print("🚀 开始更新剩余 18 个 Surge 规则文件...\n")

    # 1. Write full-rewrite files
    for fname, content in FULL_FILES.items():
        path = os.path.join(BASE_DIR, fname)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content.lstrip("\n"))
        rule_cnt = sum(1 for ln in content.splitlines() if ln.strip() and not ln.strip().startswith("#"))
        print(f"  ✅ {fname:<18} 已更新 ({rule_cnt} 条规则)")

    # 2. Patch PayPal.list
    cnt = clean_and_patch(
        "PayPal.list",
        prepend_header="""# ==============================================================================
# NAME: PayPal, Venmo, Braintree & Xoom Complete Rule-Set (PayPal.list)
# DESCRIPTION: Covers PayPal Global, Venmo, Braintree, Xoom, Honey, Zettle,
#              Hyperwallet, Paidy, Static CDNs, User-Agents & Official ASN.
# UPDATED: 2026-12
# USAGE IN SURGE (Surge.conf):
#   RULE-SET,https://raw.githubusercontent.com/zezetata/Proxyer/master/PayPal.list,"💳 PayPal",extended-matching
# ==============================================================================""",
        add_blocks=[
            (
                "# ------------------------------------------------------------------------------\n"
                "# Regional PayPal Domains, Subsidiaries (Honey / Zettle / Hyperwallet / Paidy) & ASN\n"
                "# ------------------------------------------------------------------------------",
                [
                    "DOMAIN-SUFFIX,paypal.co.uk",
                    "DOMAIN-SUFFIX,paypal.de",
                    "DOMAIN-SUFFIX,paypal.fr",
                    "DOMAIN-SUFFIX,paypal.it",
                    "DOMAIN-SUFFIX,paypal.es",
                    "DOMAIN-SUFFIX,paypal.nl",
                    "DOMAIN-SUFFIX,paypal.com.au",
                    "DOMAIN-SUFFIX,paypal.com.br",
                    "DOMAIN-SUFFIX,paypal.com.mx",
                    "DOMAIN-SUFFIX,paypal.com.tw",
                    "DOMAIN-SUFFIX,paypal.co.jp",
                    "DOMAIN-SUFFIX,paypal.net",
                    "DOMAIN-SUFFIX,paypal.org",
                    "DOMAIN-SUFFIX,paypal.co",
                    "DOMAIN-SUFFIX,paypal-static.com",
                    "DOMAIN-SUFFIX,braintree-api.com",
                    "DOMAIN-SUFFIX,venmo.me",
                    "DOMAIN-SUFFIX,honey.com",
                    "DOMAIN-SUFFIX,joinhoney.com",
                    "DOMAIN-SUFFIX,zettle.com",
                    "DOMAIN-SUFFIX,izettle.com",
                    "DOMAIN-SUFFIX,hyperwallet.com",
                    "DOMAIN-SUFFIX,paidy.com",
                    "DOMAIN-SUFFIX,chargehound.com",
                    "DOMAIN-SUFFIX,happyreturns.com",
                    "USER-AGENT,Venmo*",
                    "IP-ASN,17012,no-resolve",
                ],
            )
        ],
    )
    print(f"  ✅ {'PayPal.list':<18} 已更新 ({cnt} 条规则)")

    # 3. Patch Amazon.list
    cnt = clean_and_patch(
        "Amazon.list",
        add_blocks=[
            (
                "# ------------------------------------------------------------------------------\n"
                "# 13. Supplemented Amazon AI, AWS & Media Endpoints (补充 AI、AWS 与生态域名)\n"
                "# ------------------------------------------------------------------------------",
                [
                    "DOMAIN-SUFFIX,amazon.dev",
                    "DOMAIN-SUFFIX,kiro.aws",
                    "DOMAIN-SUFFIX,aws.training",
                    "DOMAIN-SUFFIX,primegaming.com",
                    "DOMAIN-SUFFIX,audible.co",
                    "DOMAIN,bedrock-agent-runtime.us-east-1.amazonaws.com",
                    "DOMAIN,bedrock-agent-runtime.us-west-2.amazonaws.com",
                ],
            )
        ],
    )
    print(f"  ✅ {'Amazon.list':<18} 已更新 ({cnt} 条规则)")

    # 4. Patch Meta.list
    cnt = clean_and_patch(
        "Meta.list",
        add_blocks=[
            (
                "# ------------------------------------------------------------------------------\n"
                "# 11. Supplemented Meta Core, AI, Messaging & Open Source (补充核心与开源域名)\n"
                "# ------------------------------------------------------------------------------",
                [
                    "DOMAIN-SUFFIX,meta.org",
                    "DOMAIN-SUFFIX,facebookmail.com",
                    "DOMAIN-SUFFIX,fb.audio",
                    "DOMAIN-SUFFIX,messenger.net",
                    "DOMAIN-SUFFIX,workplace.com",
                    "DOMAIN-SUFFIX,instagram.net",
                    "DOMAIN-SUFFIX,ig.com",
                    "DOMAIN-SUFFIX,metaquest.com",
                    "DOMAIN-SUFFIX,oculusforbusiness.com",
                    "DOMAIN-SUFFIX,flow.org",
                    "DOMAIN-SUFFIX,graphql.org",
                    "DOMAIN-SUFFIX,pyre-check.org",
                    "DOMAIN-SUFFIX,velox-lib.io",
                ],
            )
        ],
    )
    print(f"  ✅ {'Meta.list':<18} 已更新 ({cnt} 条规则)")

    # 5. Patch Microsoft.list (remove slideshare.net -> belongs in USA_SERVICE/Scribd)
    cnt = clean_and_patch(
        "Microsoft.list",
        remove_norms={"domain-suffix,slideshare.net"},
        add_blocks=[
            (
                "# ------------------------------------------------------------------------------\n"
                "# 13. Supplemented Microsoft Copilot, GitHub, M365 & Gaming (补充新域与生态)\n"
                "# ------------------------------------------------------------------------------",
                [
                    "DOMAIN-SUFFIX,copilot.ai",
                    "DOMAIN-SUFFIX,github.ai",
                    "DOMAIN-SUFFIX,github.net",
                    "DOMAIN-SUFFIX,githubpreview.dev",
                    "DOMAIN-SUFFIX,microsoft365.com",
                    "DOMAIN-SUFFIX,powerplatform.com",
                    "DOMAIN-SUFFIX,clipchamp.com",
                    "DOMAIN-SUFFIX,edge.surf",
                    "DOMAIN-SUFFIX,activisionblizzard.com",
                    "DOMAIN-SUFFIX,callofduty.com",
                ],
            )
        ],
    )
    print(f"  ✅ {'Microsoft.list':<18} 已更新 ({cnt} 条规则)")

    # 6. Patch Google.list (dedup 4 internal duplicates + add new Google/AI domains)
    cnt = clean_and_patch(
        "Google.list",
        add_blocks=[
            (
                "# ------------------------------------------------------------------------------\n"
                "# 13. Supplemented Google AI, Studio & Developer Domains (补充 AI 与开发者新域)\n"
                "# ------------------------------------------------------------------------------",
                [
                    "DOMAIN-SUFFIX,google.ai",
                    "DOMAIN-SUFFIX,firebase.studio",
                    "DOMAIN-SUFFIX,googlefiber.net",
                    "DOMAIN,antigravity.google",
                    "DOMAIN,gemini.google",
                    "DOMAIN,jules.google",
                    "DOMAIN,flow.google",
                    "DOMAIN,whisk.google",
                    "DOMAIN,veo.google",
                    "DOMAIN,imagen.google",
                    "DOMAIN,gemma.google",
                    "DOMAIN,idx.google",
                    "DOMAIN,cloud.google",
                    "DOMAIN,meet.google",
                    "DOMAIN,workspace.google",
                    "DOMAIN,ai.google.dev",
                ],
            )
        ],
    )
    print(f"  ✅ {'Google.list':<18} 已更新 ({cnt} 条规则)")

    # 7. Patch TikTok.list (remove fengkongcloud.com conflict with China.list)
    cnt = clean_and_patch(
        "TikTok.list",
        remove_norms={"domain-suffix,fengkongcloud.com"},
        add_blocks=[
            (
                "# ------------------------------------------------------------------------------\n"
                "# 9. Supplemented TikTok & ByteDance Overseas Apps (补充海外应用与新域)\n"
                "# ------------------------------------------------------------------------------",
                [
                    "DOMAIN-SUFFIX,tiktok.app",
                    "DOMAIN-SUFFIX,tiktokapi.com",
                    "DOMAIN-SUFFIX,tiktokw.com",
                    "DOMAIN-SUFFIX,capcut.ai",
                    "DOMAIN-SUFFIX,trae.com",
                    "DOMAIN-SUFFIX,ciciai.com",
                    "DOMAIN-SUFFIX,cici.com",
                    "DOMAIN-SUFFIX,dola.com",
                    "DOMAIN-SUFFIX,gauth.com",
                    "DOMAIN-SUFFIX,larkoffice.com",
                ],
            )
        ],
    )
    print(f"  ✅ {'TikTok.list':<18} 已更新 ({cnt} 条规则)")

    # 8. Patch APP_SERVICE.list (remove linguee.com -> in AGI.list, remove redundant subdomains)
    cnt = clean_and_patch(
        "APP_SERVICE.list",
        remove_norms={
            "domain-suffix,linguee.com",
            "domain-suffix,orientaldaily.on.cc",
            "domain-suffix,apps.binance.com",
            "domain-suffix,static.okx.com",
            "domain-suffix,papago.naver.com",
            "domain-suffix,kdrive.infomaniak.com",
        },
        add_blocks=[
            (
                "# ------------------------------------------------------------------------------\n"
                "# 10. Supplemented Non-US Services, Media, Anime & Web3 (补充非美主流服务与镜像)\n"
                "# ------------------------------------------------------------------------------",
                [
                    "DOMAIN-SUFFIX,proton.ch",
                    "DOMAIN-SUFFIX,protondrive.com",
                    "DOMAIN-SUFFIX,protonpass.com",
                    "DOMAIN-SUFFIX,mullvad.com",
                    "DOMAIN-SUFFIX,annas-archive.gs",
                    "DOMAIN-SUFFIX,annas-archive.pm",
                    "DOMAIN-SUFFIX,z-lib.gd",
                    "DOMAIN-SUFFIX,singlelogin.cc",
                    "DOMAIN-SUFFIX,heise.de",
                    "DOMAIN-SUFFIX,tagesschau.de",
                    "DOMAIN-SUFFIX,abc.net.au",
                    "DOMAIN-SUFFIX,cbc.ca",
                    "DOMAIN-SUFFIX,globalnews.ca",
                    "DOMAIN-SUFFIX,globeandmail.com",
                    "DOMAIN-SUFFIX,qobuz.com",
                    "DOMAIN-SUFFIX,niconico.jp",
                    "DOMAIN-SUFFIX,cmoa.jp",
                    "DOMAIN-SUFFIX,bookwalker.jp",
                    "DOMAIN-SUFFIX,skeb.jp",
                    "DOMAIN-SUFFIX,fantia.jp",
                    "DOMAIN-SUFFIX,line.biz",
                    "DOMAIN-SUFFIX,kakaotalk.com",
                    "DOMAIN-SUFFIX,tving.com",
                    "DOMAIN-SUFFIX,wavve.com",
                    "DOMAIN-SUFFIX,watcha.com",
                    "DOMAIN-SUFFIX,bitget.site",
                    "DOMAIN-SUFFIX,okx.cab",
                    "DOMAIN-SUFFIX,bybitglobal.com",
                    "DOMAIN-SUFFIX,hyperliquid.xyz",
                    "DOMAIN-SUFFIX,backpack.exchange",
                ],
            )
        ],
    )
    print(f"  ✅ {'APP_SERVICE.list':<18} 已更新 ({cnt} 条规则)")

    # 9. Patch USA_SERVICE.list (fix 5 comma-spaces, remove typos & cross-file conflicts)
    cnt = clean_and_patch(
        "USA_SERVICE.list",
        remove_norms={
            "domain-suffix,medium.amam",
            "domain-suffix,upwork.ctt",
            "domain-suffix,goodreads.com",
            "domain-suffix,apifox.com",
            "domain-suffix,bootcdn.net",
            "domain-suffix,inoreader.com",
            "domain-suffix,raycast.com",
            "domain-suffix,ray.so",
            "domain-suffix,miro.medium.com",
            "domain-suffix,publish.obsidian.md",
            "domain-suffix,paper.dropbox.com",
            "domain-suffix,ocsp.digicert.com",
            "domain-suffix,js.stripe.com",
            "domain,infini.money",
            "domain,www.infini.money",
            "domain,app.infini.money",
            "domain,business.infini.money",
            "domain,help.infini.money",
            "domain,developer.infini.money",
            "domain,openapi.infini.money",
            "domain,openapi-sandbox.infini.money",
            "domain,home-sandbox.infini.money",
        },
        add_blocks=[
            (
                "# ------------------------------------------------------------------------------\n"
                "# 10. Supplemented US DevTools, SaaS, Infra & Fintech (补充美国开发与基础设施新域)\n"
                "# ------------------------------------------------------------------------------",
                [
                    "DOMAIN-SUFFIX,beehiiv.com",
                    "DOMAIN-SUFFIX,kit.com",
                    "DOMAIN-SUFFIX,convertkit.com",
                    "DOMAIN-SUFFIX,vercel.live",
                    "DOMAIN-SUFFIX,resend.com",
                    "DOMAIN-SUFFIX,loops.so",
                    "DOMAIN-SUFFIX,postmarkapp.com",
                    "DOMAIN-SUFFIX,turso.io",
                    "DOMAIN-SUFFIX,temporal.io",
                    "DOMAIN-SUFFIX,inngest.com",
                    "DOMAIN-SUFFIX,trigger.dev",
                    "DOMAIN-SUFFIX,ghostty.org",
                    "DOMAIN-SUFFIX,orbstack.dev",
                    "DOMAIN-SUFFIX,astral.sh",
                    "DOMAIN-SUFFIX,ruff.rs",
                    "DOMAIN-SUFFIX,biomejs.dev",
                    "DOMAIN-SUFFIX,oxc.rs",
                    "DOMAIN-SUFFIX,tanstack.com",
                    "DOMAIN-SUFFIX,trpc.io",
                    "DOMAIN-SUFFIX,hono.dev",
                    "DOMAIN-SUFFIX,zod.dev",
                    "DOMAIN-SUFFIX,figma.site",
                    "DOMAIN-SUFFIX,framer.ai",
                    "DOMAIN-SUFFIX,rive.app",
                    "DOMAIN-SUFFIX,lottiefiles.com",
                    "DOMAIN-SUFFIX,stripe.dev",
                    "DOMAIN-SUFFIX,base.dev",
                    "DOMAIN-SUFFIX,privy.io",
                    "DOMAIN-SUFFIX,turnkey.com",
                ],
            )
        ],
    )
    print(f"  ✅ {'USA_SERVICE.list':<18} 已更新 ({cnt} 条规则)")

    # 10. Patch China.list (strip redundant *.cn, remove conflicts/typos, add Bilibili & domestic AI)
    cnt = clean_and_patch(
        "China.list",
        strip_cn_redundant=True,
        remove_norms={
            "domain-suffix,ptmsg.inch",
            "domain-suffix,v2ex.co",
            "domain-suffix,supercell.com",
            "domain-suffix,simba.taobao.com",
            "domain-suffix,tianchi.aliyun.com",
            "domain-suffix,docs.qq.com",
            "domain-suffix,livelink.qq.com",
            "domain-suffix,timi.qq.com",
            "domain-suffix,weread.qq.com",
            "domain-suffix,y.qq.com",
            "domain-suffix,baike.baidu.com",
            "domain-suffix,yiyan.baidu.com",
            "domain-suffix,cc.163.com",
            "domain-suffix,nie.163.com",
            "domain-suffix,jimeng.jianying.com",
            "domain-suffix,bohrium.dp.tech",
        },
        add_blocks=[
            (
                "# ------------------------------------------------------------------------------\n"
                "# 17. Bilibili & Supplemented Domestic AI / Cloud Services (B站与国产 AI 非 .cn 域名)\n"
                "# ------------------------------------------------------------------------------",
                [
                    "DOMAIN-SUFFIX,bilibili.com",
                    "DOMAIN-SUFFIX,bilibili.tv",
                    "DOMAIN-SUFFIX,bilivideo.com",
                    "DOMAIN-SUFFIX,bilivideo.net",
                    "DOMAIN-SUFFIX,biliapi.com",
                    "DOMAIN-SUFFIX,biliapi.net",
                    "DOMAIN-SUFFIX,biligame.com",
                    "DOMAIN-SUFFIX,biligame.net",
                    "DOMAIN-SUFFIX,hdslb.com",
                    "DOMAIN-SUFFIX,acgvideo.com",
                    "DOMAIN-SUFFIX,b23.tv",
                    "DOMAIN-SUFFIX,im9.com",
                    "DOMAIN-SUFFIX,qwen.ai",
                    "DOMAIN-SUFFIX,qwenlm.ai",
                    "DOMAIN-SUFFIX,tongyi.com",
                    "DOMAIN-SUFFIX,dashscope.com",
                    "DOMAIN-SUFFIX,modelscope.ai",
                    "DOMAIN-SUFFIX,moonshot.ai",
                    "DOMAIN-SUFFIX,z.ai",
                    "DOMAIN-SUFFIX,siliconflow.com",
                    "DOMAIN-SUFFIX,minimax.chat",
                    "DOMAIN-SUFFIX,minimaxi.com",
                    "DOMAIN-SUFFIX,hailuoai.video",
                    "DOMAIN-SUFFIX,klingai.net",
                    "DOMAIN-SUFFIX,vidu.com",
                    "DOMAIN-SUFFIX,volcengine.net",
                    "DOMAIN-SUFFIX,feishu.net",
                ],
            )
        ],
    )
    print(f"  ✅ {'China.list':<18} 已更新 ({cnt} 条规则)")

    # ==========================================================================
    # 3. Full Directory Validation (All 19 .list files)
    # ==========================================================================
    print("\n🔍 开始全局校验全部 19 个规则文件...")
    all_rules = collections.defaultdict(list)
    total_issues = 0

    for fpath in sorted(glob.glob(os.path.join(BASE_DIR, "*.list"))):
        fname = os.path.basename(fpath)
        seen = {}
        with open(fpath, "r", encoding="utf-8") as fp:
            for idx, line in enumerate(fp, 1):
                s = line.strip()
                if not s or s.startswith("#"):
                    continue
                if ", " in s or " ," in s:
                    print(f"  ⚠️  {fname}:L{idx} 逗号附近有空格: {s}")
                    total_issues += 1
                norm = s.lower()
                # Allow case-sensitive PROCESS-NAME (e.g., Cursor vs cursor)
                if norm in seen and not s.startswith("PROCESS-NAME,"):
                    print(f"  ⚠️  {fname}:L{idx} 内部重复 (同 L{seen[norm]}): {s}")
                    total_issues += 1
                seen[norm] = idx
                all_rules[norm].append(fname)

    # Intentional shared auth/telemetry across independent AI rule-sets
    allowed_shared = {
        "domain-suffix,auth0.com",
        "domain,api-iam.intercom.io",
        "domain,widget.intercom.io",
        "domain,js.intercomcdn.com",
        "domain,featuregates.org",
        "domain,prodregistryv2.org",
    }
    conflicts = [
        (r, sorted(set(fs)))
        for r, fs in sorted(all_rules.items())
        if len(set(fs)) > 1 and r not in allowed_shared
    ]

    if conflicts:
        print("\n⚠️  发现跨文件重复：")
        for r, fs in conflicts:
            print(f"  - {r} -> {fs}")
        total_issues += len(conflicts)

    if total_issues == 0:
        print("✅ 全部 19 个规则文件校验通过：零语法错误、零内部重复、零意外跨文件冲突！")
    else:
        print(f"\n共检测到 {total_issues} 个待检查项，请按上方提示复核。")


if __name__ == "__main__":
    main()
