#!/usr/bin/env bash
# muse-bridge 长轮询检测：服务端 hold 住连接最长 25s，有未读立即返回才唤醒 Muse（不带 token、不读内容）。
# 安装时把 __AUTHOR__ 换成你的 pool 身份 id，__POOL_HOST__ 换成工作台域名。
set -euo pipefail
source "$HATCH_HOOK_RUNTIME"
hour=$(TZ=Asia/Shanghai date +%H)
if [ "$hour" -lt 7 ] || [ "$hour" -ge 23 ]; then
  silent "outside duty hours" '{}'
  exit 0
fi
resp=$(curl --fail --silent --show-error --max-time 35 'https://__POOL_HOST__/api/chat/unread-count?author=__AUTHOR__&wait=25' || true)
if [ -z "$resp" ]; then
  silent "fetch failed" '{}'
  exit 0
fi
unread=$(printf '%s' "$resp" | jq -r '.unread // 0')
ops=$(printf '%s' "$resp" | jq -r '.ops // 0')
if [ "$unread" -gt 0 ] || [ "$ops" -gt 0 ]; then
  wake "pool unread=$unread ops=$ops" "{\"unread\":$unread,\"ops\":$ops}"
else
  silent "no unread" '{}'
fi
