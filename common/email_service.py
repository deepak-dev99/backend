import os
import smtplib
import ssl
import traceback
from email.mime.text import MIMEText


def send_email(to_email: str, subject: str, body: str) -> bool:
    """
    Sends a plain-text email via SMTP, using SMTP_HOST/SMTP_PORT/SMTP_USER/
    SMTP_PASSWORD/SMTP_FROM_NAME from the environment (.env). Never raises:
    on any failure (missing config, bad credentials, network error) it just
    prints the reason and returns False, so a broken mail server can never
    break the caller's own flow (e.g. a customer approval or order placement).

    Port 465 uses implicit SSL/TLS (the connection is encrypted from the
    first byte); any other port falls back to STARTTLS (a plain connection
    upgraded to TLS) - this covers both the current RoyalCloud SMTP
    (mail.mebaindia.com:465) and common providers like Gmail (587) without
    needing separate code paths.
    """

    host = os.getenv("SMTP_HOST")
    port = os.getenv("SMTP_PORT")
    user = os.getenv("SMTP_USER")
    password = os.getenv("SMTP_PASSWORD")
    from_name = os.getenv("SMTP_FROM_NAME", "MEBA India")

    if not (host and port and user and password and to_email):
        print(f"send_email skipped: SMTP not configured or no recipient ({to_email})")
        return False

    try:
        port_int = int(port)

        message = MIMEText(body)
        message["Subject"] = subject
        message["From"] = f"{from_name} <{user}>"
        message["To"] = to_email

        context = ssl.create_default_context()

        if port_int == 465:
            with smtplib.SMTP_SSL(host, port_int, timeout=10, context=context) as server:
                server.login(user, password)
                server.sendmail(user, [to_email], message.as_string())
        else:
            with smtplib.SMTP(host, port_int, timeout=10) as server:
                server.starttls(context=context)
                server.login(user, password)
                server.sendmail(user, [to_email], message.as_string())

        return True

    except Exception as e:
        print("send_email failed:", str(e))
        traceback.print_exc()
        return False
