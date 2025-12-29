from imap_tools import MailBox
from dotenv import load_dotenv
import re
import os

load_dotenv()

MAIL_USERNAME = os.getenv("MAIL_USERNAME")
MAIL_PASSWORD = os.getenv("MAIL_PASSWORD")

STATE_FILE = "last_uid.txt"

def get_last_uid():
    if not os.path.exists(STATE_FILE):
        return 0
    with open(STATE_FILE, "r") as f:
        return int(f.read().strip())

def save_last_uid(uid):
    with open(STATE_FILE, "w") as f:
        f.write(str(uid))

def revisar_correos():
    last_uid = get_last_uid()
    nuevos_pagos = []

    with MailBox("imap.gmail.com").login(MAIL_USERNAME, MAIL_PASSWORD, "INBOX") as mb:
        for msg in mb.fetch(reverse=True):
            uid = int(msg.uid)
            if uid <= last_uid:
                continue

            texto = msg.text or ""

            patron = (
                r"Bancolombia:\s*(.*?),\s*recibiste un pago de\s*(.*?)\s*"
                r"por\s*\$([\d\.,]+)\s*.*?"
                r"el\s*(\d{2}/\d{2}/\d{4})\s*a las\s*(\d{2}:\d{2})"
            )

            match = re.search(patron, texto, re.DOTALL)

            if match:
                pago = {
                    "uid": uid,
                    "comercio": match.group(1).strip(),
                    "pagador": re.sub(r"\s+", " ", match.group(2)).strip(),
                    "monto": match.group(3),
                    "fecha": match.group(4),
                    "hora": match.group(5),
                }

                nuevos_pagos.append(pago)
                save_last_uid(uid)

    return nuevos_pagos