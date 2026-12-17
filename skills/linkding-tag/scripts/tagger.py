#!/usr/bin/env python3
# PURPOSE: Rule-based tag suggestion for Linkding bookmarks (1-3 lowercase tags from URL/title/description)
# USAGE: from tagger import tag_for; tags = tag_for(bookmark_dict)
# LICENSE: MIT License / (C) @sxlderek
# REQUIRE: Python 3 (stdlib only)
import re
from urllib.parse import urlparse
RULES=[
 (r"v2ray|xray|vless|vmess|trojan|shadowsocks|sing-?box|clash|proxy|gfw|翻墙|机场|wireguard|openvpn|vpn|edgetunnel|argo|netch|hysteria|tuic|reality", ["gfw","proxy"]),
 (r"cloudflare|workers?\.dev|wrangler", ["cloudflare"]),
 (r"\bai\b|gpt|llm|chatgpt|claude|gemini|ollama|openai|deepseek|qwen|agent|mcp|prompt|stable diffusion|midjourney|comfyui|人工智能|大模型", ["ai"]),
 (r"docker|container|kubernetes|k8s|compose", ["docker","selfhost"]),
 (r"self-?host|homelab|home server|nas|openmediavault|proxmox|pve\b|unraid|truenas", ["selfhost"]),
 (r"file manager|file browser|filebrowser|tinyfilemanager|webdav|ftp|sftp|nextcloud|seafile|drive|网盘|云盘", ["file-manager","selfhost"]),
 (r"bookmark|linkding|start ?page|new tab", ["bookmark"]),
 (r"email|mail server|postfix|dovecot|smtp|webmail|imap|spam|dkim|spf|dmarc", ["email","postmaster"]),
 (r"video|youtube|bilibili|iptv|stream|plex|jellyfin|emby|影视|视频|直播|m3u", ["video","streaming"]),
 (r"music|audio|mp3|spotify|音乐", ["music"]),
 (r"photo|image|picture|wallpaper|图片|相册|美颜|selfie", ["photo"]),
 (r"windows|win11|win10|powershell|microsoft|office|kms|activation|winget|scoop|chocolatey", ["windows"]),
 (r"android|lineage|apk|手机|安卓", ["android"]),
 (r"iphone|ios\b|ipad|apple", ["ios"]),
 (r"linux|debian|ubuntu|arch|fedora|bash|zsh|shell|terminal|命令行", ["linux"]),
 (r"backup|restic|duplicati|borg|rsync|备份", ["backup"]),
 (r"monitor|uptime|grafana|prometheus|netdata|监控", ["monitor"]),
 (r"download|downloader|torrent|aria2|yt-dlp|下载", ["download"]),
 (r"browser|chrome|firefox|extension|插件|userscript|tampermonkey", ["browser-extension"]),
 (r"cheat ?sheet|速查|手册|tutorial|guide|教程|how to|howto", ["cheatsheet"]),
 (r"awesome|list of|collection|合集|大全", ["awesome"]),
 (r"wiki|knowledge|notes?|note-taking|obsidian|notion|笔记", ["wiki"]),
 (r"blog|博客", ["blog"]),
 (r"game|gaming|steam|游戏", ["game"]),
 (r"3d print|octoprint|thingiverse|stl|打印", ["3d-print"]),
 (r"dns|domain|域名|ddns", ["dns"]),
 (r"ssl|tls|certificate|证书", ["ssl"]),
 (r"security|password|2fa|totp|加密|安全|vpn", ["security"]),
 (r"china|chinese|中国|中文|香港|台湾|大陆", ["china","chinese"]),
 (r"money|bank|tax|itin|finance|银行|税务|赚钱|支付", ["money"]),
 (r"free|免费|免费|gratis", ["free"]),
 (r"open ?source|foss|开源", ["foss"]),
 (r"api\b|sdk|developer|programming|code|coding|开发|编程", ["develop"]),
 (r"cam\b|camgirl|chaturbate|stripchat|jav|adult|xxx|色情|成人", ["xxx","cam"]),
 (r"obs\b|obsstudio|直播推流", ["obsstudio"]),
 (r"remote|rdp|vnc|远程", ["remote-control"]),
 (r"s3\b|storage|存储|对象存储|minio", ["storage","s3"]),
 (r"translate|translation|翻译", ["translate"]),
 (r"search engine|搜索引擎|搜索", ["search"]),
 (r"rss|feed reader", ["rss"]),
 (r"chat|telegram|whatsapp|discord|聊天|消息", ["chat"]),
 (r"pdf\b|ebook|epub|电子书", ["ebook"]),
 (r"design|ui\b|ux\b|icon|font|设计|图标|字体", ["design"]),
 (r"shop|store|buy|price|购物|商城", ["shopping"]),
 (r"news|新闻", ["news"]),
 (r"forum|论坛|bbs|tieba|贴吧|community", ["forum"]),
 (r"weather|天气", ["weather"]),
 (r"map\b|地图|travel|旅行|旅游", ["travel"]),
 (r"health|medical|健康|医疗", ["health"]),
 (r"learn|course|education|学习|课程", ["learn"]),
]
RULES += [
 (r"vps|hosting|server host|bandwagon|pacificrack|ovhcloud", ["vps","cloud"]),
 (r"openwrt|router|路由器|mesh|wifi|wisp", ["openwrt","network"]),
 (r"directory list|directorylister|h5ai|quixplorer|php directory|file index", ["file-manager","selfhost"]),
 (r"url shortener|shlink|short url|短链接", ["url","selfhost"]),
 (r"screen capture|capture your screen|截图|录屏", ["screen-capture"]),
 (r"joke|笑話|funny|humor", ["fun"]),
 (r"poetry|poems|詩|诗", ["poetry"]),
 (r"導航|导航|navigation site|资源库|收藏夹|index of resources", ["index"]),
 (r"operating system|netboot|easy2boot|bootable|系统安装", ["os","tools"]),
 (r"dashboard|personal dashboard|startpage", ["dashboard"]),
 (r"privatebin|pastebin|paste", ["selfhost","tools"]),
 (r"flowchart|diagram|treesheet|思维导图", ["diagram"]),
 (r"vimrc|vim\b", ["vim","editor"]),
 (r"sticker|whatsapp sticker|贴纸", ["sticker"]),
 (r"address generat|地址生成|虚拟身份", ["tools"]),
 (r"cms\b|flat-file|wordpress|grav|bludit|建站", ["cms","selfhost"]),
 (r"guacamole|meshcentral|aspia|xpra|remote desktop", ["remote-control","selfhost"]),
 (r"peertube|owncast|直播平台", ["video","streaming","selfhost"]),
 (r"jami|riot|matrix|messenger|communication|通讯", ["chat"]),
 (r"flutter|build apps|app development", ["develop","app"]),
 (r"shotcut|video editor|剪辑", ["video","editor"]),
 (r"qemu|kvm|virtual machine|虚拟机|mac os x as", ["vm"]),
 (r"cipher|tls|ssl|加密配置", ["ssl","security"]),
 (r"cockpit|sandstorm|panel|管理面板", ["admin","selfhost"]),
 (r"flexget|automation|ifttt|recipes|自动化", ["automation"]),
 (r"documentation|couscous|docs site|文档", ["wiki"]),
 (r"game studio|gb studio|游戏开发", ["game","develop"]),
 (r"weibo|微博|social|社交", ["social","chinese"]),
 (r"護照|护照|passport|bno|寄件|移民", ["travel","hongkong"]),
 (r"情色|麻豆|含羞草|erotic|sex\b|av名詞|av名词", ["xxx"]),
 (r"discography|teresa teng|鄧麗君|邓丽君|歌手", ["music","chinese"]),
 (r"software|tool\b|utility|工具|app\b", ["tools"]),
 (r"server|服务器|伺服器", ["selfhost"]),
]
DOMAIN_TAGS={
 "github.com":["github"],"gist.github.com":["github","cheatsheet"],
 "youtube.com":["video"],"youtu.be":["video"],"bilibili.com":["video","chinese"],
 "medium.com":["blog"],"thingiverse.com":["3d-print"],
 "chaturbate.com":["xxx","cam"],"camvideos.me":["xxx","cam"],
 "scanlover.com":["xxx"],"videochatencasa.com":["xxx","cam"],"camshowdownload.com":["xxx","cam"],
 "howtoforge.com":["linux","cheatsheet"],"linuxbabe.com":["linux","cheatsheet"],
 "docs.microsoft.com":["windows","cheatsheet"],"learn.microsoft.com":["windows","cheatsheet"],
 "xda-developers.com":["android"],"thefreecountry.com":["free","download"],
 "opensource.com":["foss"],"codeproject.com":["develop"],"geekrar.com":["download"],
 "afterlogic.org":["email","selfhost"],"cyberduck.io":["file-manager"],
 "bookstackapp.com":["wiki","selfhost"],"linux.do":["forum","chinese"],"ck101.com":["forum","chinese"],"gitlab.io":["develop"],"sourceforge.net":["foss","download"],"tumblr.com":["blog"],"superuser.com":["cheatsheet"],"hk01.com":["news","chinese"],
}
def tag_for(b):
    host=urlparse(b["url"]).netloc.lower()
    if host.startswith("www."): host=host[4:]
    text=(b["url"]+" "+(b.get("title") or "")+" "+(b.get("description") or "")).lower()
    tags=[]
    for pat,ts in RULES:
        if re.search(pat,text):
            for t in ts:
                if t not in tags: tags.append(t)
        if len(tags)>=3: break
    for t in DOMAIN_TAGS.get(host,[]):
        if t not in tags: tags.append(t)
    tags=tags[:3]
    if not tags:
        # fallback by host type
        if host.endswith(".github.io") or host.endswith(".gitlab.io"): tags=["develop"]
        elif "sordum" in host or "rg-adguard" in host: tags=["windows","tools"]
        elif "markdeep" in text: tags=["markdown","tools"]
        elif "glabels" in host: tags=["tools","print"]
        elif "droid" in host: tags=["android","tools"]
        elif "e_mail" in text or "e-mail" in text: tags=["email","cheatsheet"]
        elif "htm" in text and "html" in text: tags=["tools","convert"]
        elif re.search(r"shop|store|buy|mall",host): tags=["shopping"]
        elif re.search(r"blog|wordpress|medium",host): tags=["blog"]
        elif re.search(r"forum|bbs|discuss",host): tags=["forum"]
        elif re.search(r"wiki",host): tags=["wiki"]
        elif re.search(r"docs?\.|documentation|manual",host): tags=["cheatsheet"]
        elif re.search(r"download|soft|app",host): tags=["download"]
        else: tags=["web"]
    return tags[:3]
