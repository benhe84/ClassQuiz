# SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
#
# SPDX-License-Identifier: MPL-2.0
import asyncio
import os
import smtplib
import ssl
from email.message import EmailMessage
from email.utils import formatdate, make_msgid

from jinja2 import Environment, PackageLoader, select_autoescape

from classquiz.config import settings, redis
from classquiz.db.models import User

settings = settings()

jinja = Environment(
    loader=PackageLoader("classquiz.emails", "templates"),
    autoescape=select_autoescape(["html", "xml", "jinja2"]),
    enable_async=True,
)

TEXTS = {
    "register": {
        "de": {
            "subject": "Bestätige deine E-Mail-Adresse",
            "heading": "Willkommen bei ClassQuiz!",
            "text": "Bestätige bitte deine E-Mail-Adresse, danach kannst du dich anmelden.",
            "button": "E-Mail-Adresse bestätigen",
            "hint": "Du hast dich nicht registriert? Dann kannst du diese E-Mail ignorieren.",
        },
        "en": {
            "subject": "Verify your email",
            "heading": "Welcome to ClassQuiz!",
            "text": "Please confirm your email address. After that, you can log in.",
            "button": "Confirm email address",
            "hint": "You didn't register? Then you can ignore this email.",
        },
    },
    "forgotten_password": {
        "de": {
            "subject": "Passwort zurücksetzen",
            "heading": "Neues Passwort festlegen",
            "text": "Über den Link legst du ein neues Passwort fest. Er gilt eine Stunde und nur einmal.",
            "button": "Passwort zurücksetzen",
            "hint": "Du wolltest dein Passwort nicht ändern? Dann kannst du diese E-Mail ignorieren.",
        },
        "en": {
            "subject": "Reset your password",
            "heading": "Choose a new password",
            "text": "Use the link to choose a new password. It is valid for one hour and only once.",
            "button": "Reset password",
            "hint": "You didn't want to change your password? Then you can ignore this email.",
        },
    },
}


def get_mail_language(accept_language: str | None) -> str:
    """German for browsers which prefer German, English for everyone else."""
    return "de" if (accept_language or "").strip().lower().startswith("de") else "en"


def _send_mail(msg: EmailMessage) -> None:
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    # Not verified (as before), so that mail servers with self-signed certificates keep working
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    if settings.mail_port == 465:
        server = smtplib.SMTP_SSL(settings.mail_server, settings.mail_port, timeout=30, context=context)
    else:
        server = smtplib.SMTP(settings.mail_server, settings.mail_port, timeout=30)
    with server:
        if settings.mail_port != 465:
            server.starttls(context=context)
        server.login(settings.mail_username, settings.mail_password)
        server.send_message(msg)


async def _send(kind: str, to: str, link: str, language: str) -> None:
    texts = TEXTS[kind][language]
    msg = EmailMessage()
    msg["Subject"] = texts["subject"]
    msg["From"] = settings.mail_address
    msg["To"] = to
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid(domain=settings.mail_address.rpartition("@")[2] or None)
    msg.set_content(f"{texts['heading']}\n\n{texts['text']}\n\n{link}\n\n{texts['hint']}\n")
    html = await jinja.get_template("mail.jinja2").render_async(**texts, link=link, language=language)
    msg.add_alternative(html, subtype="html")
    # smtplib blocks. In the event loop, it would stop all running games until the mail is sent
    await asyncio.to_thread(_send_mail, msg)


async def send_register_email(user: User, language: str = "en"):
    if user is None:
        raise ValueError("User not found")
    await _send("register", user.email, f"{settings.root_address}/api/v1/users/verify/{user.verify_key}", language)


async def send_forgotten_password_email(email: str, language: str = "en"):
    user = await User.objects.get_or_none(email=email)
    if user is None:
        raise ValueError("User not found")
    token = os.urandom(32).hex()
    await redis.set(f"reset_passwd:{token}", str(user.id), ex=3600)
    await _send("forgotten_password", email, f"{settings.root_address}/account/password-reset?token={token}", language)
