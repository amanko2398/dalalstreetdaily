from __future__ import annotations

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import resend

from dalalstreetdaily.settings import Settings


class Mailer:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def send(self, subject: str, html: str, text: str) -> None:
        if not self.settings.recipient_email:
            raise RuntimeError("RECIPIENT_EMAIL is required to send mail")
        if self.settings.send_provider == "resend":
            self._send_resend(subject, html, text)
        else:
            self._send_smtp(subject, html, text)

    def _send_resend(self, subject: str, html: str, text: str) -> None:
        if not self.settings.resend_api_key:
            raise RuntimeError("RESEND_API_KEY is required for Resend delivery")
        resend.api_key = self.settings.resend_api_key
        resend.Emails.send(
            {
                "from": str(self.settings.sender_email),
                "to": [str(self.settings.recipient_email)],
                "subject": subject,
                "html": html,
                "text": text,
            }
        )

    def _send_smtp(self, subject: str, html: str, text: str) -> None:
        host = self.settings.smtp_host
        username = self.settings.smtp_username
        password = self.settings.smtp_password
        if host is None or username is None or password is None:
            raise RuntimeError("SMTP_HOST, SMTP_USERNAME and SMTP_PASSWORD are required")
        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = str(self.settings.sender_email)
        message["To"] = str(self.settings.recipient_email)
        message.attach(MIMEText(text, "plain"))
        message.attach(MIMEText(html, "html"))
        with smtplib.SMTP(host, self.settings.smtp_port) as server:
            server.starttls()
            server.login(username, password)
            server.send_message(message)
