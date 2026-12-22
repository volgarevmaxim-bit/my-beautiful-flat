#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Короткий алерт в Telegram через Bot API (stdlib).

Запускается из GitHub Actions (workflow crawl-alert.yml): с домашнего ПК
api.telegram.org без VPN недоступен, поэтому локальные cron-алерты Hermes
(telegram:8995769780) молча таймаутились — релей через Actions работает всегда.

Env:
  TELEGRAM_BOT_TOKEN — секрет Actions (обязателен)
  ALERT_TEXT         — текст алерта (или argv[1])
  ALERT_CHAT_ID      — chat_id получателя; иначе config/telegram.json chat_id
"""
import json
import os
import sys
import urllib.request


def env(name):
    return (os.environ.get(name) or "").strip().strip('"').strip("'")


def main():
    token = env("TELEGRAM_BOT_TOKEN")
    text = (sys.argv[1] if len(sys.argv) > 1 else env("ALERT_TEXT")).strip()
    if not token:
        sys.exit("FAIL: TELEGRAM_BOT_TOKEN не задан")
    if not text:
        sys.exit("FAIL: пустой текст алерта")
    chat_id = env("ALERT_CHAT_ID")
    if not chat_id:
        try:
            with open("config/telegram.json", encoding="utf-8") as f:
                chat_id = str(json.load(f).get("chat_id") or "")
        except OSError:
            chat_id = ""
    if not chat_id:
        sys.exit("FAIL: chat_id не задан (ALERT_CHAT_ID / config/telegram.json)")
    payload = {
        "chat_id": int(chat_id),
        "text": text[:4000],
        "link_preview_options": {"is_disabled": True},
    }
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        resp = json.loads(r.read().decode())
    if not resp.get("ok"):
        sys.exit(f"FAIL send: {resp.get('description')}")
    print(f"OK message_id={resp['result']['message_id']} chat_id={chat_id}")


if __name__ == "__main__":
    main()
