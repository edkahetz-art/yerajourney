"""Kutuma ripoti ya leads kwa Email (SMTP) na/au Telegram. Zote ni hiari."""
from __future__ import annotations

import os
import smtplib
from email.mime.text import MIMEText

import requests


def send_email(subject: str, body: str) -> bool:
    host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    user, pwd, to = os.getenv("SMTP_USER"), os.getenv("SMTP_PASSWORD"), os.getenv("LEADS_EMAIL_TO")
    if not (user and pwd and to):
        return False
    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"], msg["From"], msg["To"] = subject, user, to
    with smtplib.SMTP(host, int(os.getenv("SMTP_PORT", "587")), timeout=30) as s:
        s.starttls()
        s.login(user, pwd)
        s.sendmail(user, [a.strip() for a in to.split(",")], msg.as_string())
    print(f"Email imetumwa kwa {to}")
    return True


def send_telegram(body: str) -> bool:
    token, chat = os.getenv("TELEGRAM_BOT_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
    if not (token and chat):
        return False
    for i in range(0, len(body), 4000):  # Telegram ina kikomo cha herufi 4096
        requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                      json={"chat_id": chat, "text": body[i:i + 4000], "disable_web_page_preview": True},
                      timeout=20).raise_for_status()
    print("Telegram imetumwa")
    return True
