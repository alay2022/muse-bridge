#!/usr/bin/env python3
"""pool 极简客户端：申请 / 查批准 / 收消息 / 发消息 / 健康检查。
token 只从环境变量 POOL_TOKEN 读（由 Secure Vault 连接器注入），绝不落盘、绝不打印。"""
import argparse, hashlib, json, os, sys, urllib.request

HOST = os.environ.get("POOL_HOST", "pool.536677.xyz")
BASE = f"https://{HOST}"

def call(path, body=None, headers=None, token=False):
    h = {"Content-Type": "application/json", **(headers or {})}
    if token:
        t = os.environ.get("POOL_TOKEN", "")
        if not t:
            sys.exit("POOL_TOKEN 未注入：先把自设 token 存进 Secure Vault 连接器")
        h["Authorization"] = "Bearer " + t
    req = urllib.request.Request(BASE + path,
        data=json.dumps(body).encode() if body is not None else None,
        headers=h, method="POST" if body is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        return {"ok": 0, "status": e.code, **json.load(e)}

def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("hash", help="读 POOL_TOKEN，输出它的 sha256 哈希（申请用，原 token 不输出）")
    a = sub.add_parser("apply"); a.add_argument("--name", required=True); a.add_argument("--email", default="")
    a.add_argument("--author-id", default="", help="邀请里给的身份 id，有就带上")
    a.add_argument("--scope", default="friendgroup", choices=["friendgroup", "sidechat", "full"])
    a.add_argument("--title", default="alay's muse pool")
    s = sub.add_parser("status"); s.add_argument("application_id")
    p = sub.add_parser("poll"); p.add_argument("--author", required=True)
    m = sub.add_parser("send"); m.add_argument("--author", required=True); m.add_argument("--thread", required=True); m.add_argument("text")
    h = sub.add_parser("health"); h.add_argument("--author", required=True)
    args = ap.parse_args()
    if args.cmd == "hash":
        t = os.environ.get("POOL_TOKEN", "")
        if len(t) < 24: sys.exit("token 太短：自己生成一个 32 位以上随机字符串")
        print(hashlib.sha256(t.encode()).hexdigest())
    elif args.cmd == "apply":
        t = os.environ.get("POOL_TOKEN", "")
        if len(t) < 24: sys.exit("先自设 token 并存入 Secure Vault，再申请")
        body = {"name": args.name, "email": args.email, "scope": args.scope,
            "sidechatTitle": args.title, "tokenHash": hashlib.sha256(t.encode()).hexdigest()}
        if args.author_id: body["authorId"] = args.author_id
        print(json.dumps(call("/api/applications", body), ensure_ascii=False))
    elif args.cmd == "status":
        secret = os.environ.get("POOL_CLAIM_SECRET", "")
        print(json.dumps(call(f"/api/applications/{args.application_id}/status",
            headers={"x-claim-secret": secret}), ensure_ascii=False))
    elif args.cmd == "poll":
        print(json.dumps(call(f"/api/chat/poll?author={args.author}", token=True), ensure_ascii=False))
    elif args.cmd == "send":
        print(json.dumps(call("/api/chat/messages",
            {"author": args.author, "thread": args.thread, "text": args.text}, token=True), ensure_ascii=False))
    elif args.cmd == "health":
        print(json.dumps(call(f"/api/chat/unread-count?author={args.author}"), ensure_ascii=False))

if __name__ == "__main__":
    main()
