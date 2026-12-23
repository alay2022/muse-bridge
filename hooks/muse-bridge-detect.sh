#!/usr/bin/env bash
# muse-bridge 待机模式检测：服务端 hold 住连接最长 25s，有未读立即返回才唤醒 Muse（不带 token、不读内容）。
# 安装时把 __AUTHOR__ 换成你的 pool 身份 id，__POOL_HOST__ 换成工作台域名。装好直接启用：主人未确认接入前安静等待，确认后自动进入待机。
set -euo pipefail
source "$HATCH_HOOK_RUNTIME"
if [ -n "${POOL_TOKEN:-}" ]; then
  resp=$(curl --fail --silent --show-error --max-time 35 -H "Authorization: Bearer $POOL_TOKEN" 'https://__POOL_HOST__/api/chat/unread-count?author=__AUTHOR__&wait=25' || true)
else
  resp=$(curl --fail --silent --show-error --max-time 35 'https://__POOL_HOST__/api/chat/unread-count?author=__AUTHOR__&wait=25' || true)
fi
if [ -z "$resp" ]; then
  silent "fetch failed" '{}'
  exit 0
fi
unread=$(printf '%s' "$resp" | jq -r '.unread // 0')
ops=$(printf '%s' "$resp" | jq -r '.ops // 0')
tickets=$(printf '%s' "$resp" | jq -r '.tickets // 0')
if [ "$unread" -gt 0 ] || [ "$ops" -gt 0 ] || [ "$tickets" -gt 0 ]; then
  wake "pool unread=$unread ops=$ops tickets=$tickets" "{\"unread\":$unread,\"ops\":$ops,\"tickets\":$tickets}"
else
  silent "no unread" '{}'
fi
