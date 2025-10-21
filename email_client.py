import smtplib
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from typing import Tuple


class Client:
    def __init__(self, user, pwd, host, port):
        self.user = user
        self.password = pwd
        self.host = host
        self.port = port
        self.server = None

    def __enter__(self) -> None:
        # Establish connection
        try:
            if self.port == 465:
                # Use SMTP_SSL for port 465 (implicit SSL/TLS)
                self.server = smtplib.SMTP_SSL(host=self.host, port=self.port)
            else:
                # Use SMTP with STARTTLS for port 587 or other ports
                self.server = smtplib.SMTP(host=self.host, port=self.port)
                self.server.starttls()

            self.server.login(self.user, self.password)
            return self

        except Exception as conn_err:
            print(f"❌ Error connecting to {self.host}: {conn_err}")
            raise ConnectionError(conn_err)

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        print(exc_type, exc_val, exc_tb)
        print(type(exc_type), type(exc_val), type(exc_tb))
        self.server.quit()

    def send(self, to: str, subject: str, body: str, attachment: Tuple[bytes, str] | str = None) -> None:
        # attachment Tuple[bytes: File read bytes, str: filename for email attachment metadata]
        try:
            msg = MIMEMultipart()
            msg["From"] = self.user
            msg["To"] = to
            msg["Subject"] = subject
            msg.attach(MIMEText(body, "plain", "utf-8"))
            if isinstance(attachment, tuple):
                part = MIMEApplication(attachment[0], Name=attachment[1])
                part["Content-Disposition"] = f'attachment; filename="{attachment[1]}"'
                msg.attach(part)

            if isinstance(attachment, str):
                with open(attachment, "rb") as attachment_file:
                    attachment_name = Path(attachment).name  # Only filename as metadata
                    part = MIMEApplication(attachment_file.read(), Name=attachment_name)
                part["Content-Disposition"] = f'attachment; filename="{attachment_name}"'
                msg.attach(part)

            self.server.sendmail(self.user, to, msg.as_string())
            print(f"Email sent to: {to}")

        except Exception as msg_err:
            print(f"❌ Error sending email: {msg_err}")