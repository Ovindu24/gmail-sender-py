import smtplib
import csv
import os
import sys
from email.message import EmailMessage
from email.utils import formataddr
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

GMAIL_USER = os.getenv("GMAIL_USER")
GMAIL_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")
SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587


def _smtp_connection():
    if not GMAIL_USER or not GMAIL_PASSWORD:
        sys.exit(
            "Error: GMAIL_USER or GMAIL_APP_PASSWORD not set in .env file."
        )
    server = smtplib.SMTP(SMTP_HOST, SMTP_PORT)
    server.ehlo()
    server.starttls()
    server.login(GMAIL_USER, GMAIL_PASSWORD)
    return server


def _build_message(to_addr, subject, body, attachment_path=None):
    msg = EmailMessage()
    msg["From"] = formataddr(("Email Sender", GMAIL_USER))
    msg["To"] = to_addr
    msg["Subject"] = subject
    msg.set_content(body)

    if attachment_path:
        path = Path(attachment_path)
        if not path.is_file():
            sys.exit(f"Error: Attachment not found: {attachment_path}")
        with open(path, "rb") as f:
            data = f.read()
        msg.add_attachment(data, maintype="application", subtype="octet-stream", filename=path.name)

    return msg


def send_single():
    print("\n--- Send Single Email ---")
    to = input("To: ").strip()
    subject = input("Subject: ").strip()
    print("Body (type END on a new line to finish):")
    lines = []
    while True:
        line = input()
        if line.strip() == "END":
            break
        lines.append(line)
    body = "\n".join(lines)
    attachment = input("Attachment path (leave blank for none): ").strip() or None

    msg = _build_message(to, subject, body, attachment)
    with _smtp_connection() as server:
        server.send_message(msg)
    print(f"Email sent to {to}")


def send_bulk():
    print("\n--- Send Bulk Emails ---")
    csv_path = input("CSV file path (columns: email,name): ").strip()
    subject = input("Subject: ").strip()
    print("Body (use {name} as a placeholder; type END on a new line to finish):")
    lines = []
    while True:
        line = input()
        if line.strip() == "END":
            break
        lines.append(line)
    body_template = "\n".join(lines)
    attachment = input("Attachment path (leave blank for none): ").strip() or None

    if not Path(csv_path).is_file():
        sys.exit(f"Error: CSV file not found: {csv_path}")

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        recipients = list(reader)

    if not recipients:
        sys.exit("Error: CSV file is empty or has no data rows.")

    print(f"\nSending to {len(recipients)} recipient(s)...")
    with _smtp_connection() as server:
        for row in recipients:
            email = row.get("email", "").strip()
            name = row.get("name", "").strip()
            if not email:
                print(f"  Skipping row with missing email: {row}")
                continue
            personalized_body = body_template.replace("{name}", name)
            msg = _build_message(email, subject, personalized_body, attachment)
            server.send_message(msg)
            print(f"  Sent to {email} ({name})")

    print("Bulk send complete.")


def send_with_attachment():
    print("\n--- Send Email with Attachment ---")
    to = input("To: ").strip()
    subject = input("Subject: ").strip()
    print("Body (type END on a new line to finish):")
    lines = []
    while True:
        line = input()
        if line.strip() == "END":
            break
        lines.append(line)
    body = "\n".join(lines)
    attachment = input("Attachment path: ").strip()

    msg = _build_message(to, subject, body, attachment)
    with _smtp_connection() as server:
        server.send_message(msg)
    print(f"Email with attachment sent to {to}")


MENU = """
╔══════════════════════════════╗
║       Gmail Email Sender     ║
╠══════════════════════════════╣
║  1. Send to one person       ║
║  2. Send bulk from CSV       ║
║  3. Send with attachment     ║
║  4. Exit                     ║
╚══════════════════════════════╝
"""

ACTIONS = {
    "1": send_single,
    "2": send_bulk,
    "3": send_with_attachment,
}


def main():
    print(MENU)
    while True:
        choice = input("Choose an option (1-4): ").strip()
        if choice == "4":
            print("Goodbye.")
            break
        action = ACTIONS.get(choice)
        if action:
            action()
            print()
            print(MENU)
        else:
            print("Invalid choice. Please enter 1, 2, 3, or 4.")


if __name__ == "__main__":
    main()
