import logging
import threading
from django.conf import settings
import requests

logger = logging.getLogger("ManoharTrustMessaging")

MESSAGING_SERVICE_BASE_URL = getattr(settings, 'MESSAGING_SERVICE_BASE_URL', 'https://mou.pavitech.in/messaging-service')
MESSAGING_SERVICE_API_KEY = getattr(settings, 'MESSAGING_SERVICE_API_KEY', 'mms_live_manohar_4412e529bb')
CLIENT_ID = "manohartrust"

def _dispatch_task(endpoint: str, payload: dict):
    try:
        url = f"{MESSAGING_SERVICE_BASE_URL.rstrip('/')}{endpoint}"
        headers = {
            "X-Api-Key": MESSAGING_SERVICE_API_KEY,
            "Content-Type": "application/json"
        }
        res = requests.post(url, json=payload, headers=headers, timeout=5.0)
        logger.info(f"Master Gateway response [{res.status_code}] for {endpoint}")
    except Exception as e:
        logger.warning(f"Master Gateway dispatch failed non-fatally: {e}")

def send_member_welcome_email(name, email, phone, waphone, bloodg, profession, skills):
    """Sends branded welcome email via Manohar Trust's STARTTLS 587 through Master Gateway."""
    payload = {
        "client_id": CLIENT_ID,
        "to": [email, "manoharsevasamithi@manohartrust.org"],
        "subject": "Your Details are Submitted Successfully @ ManoharTrust",
        "template": "member_welcome_email",
        "context": {
            "name": name,
            "phone": phone,
            "waphone": waphone,
            "bloodg": bloodg,
            "profession": profession,
            "skills": skills
        }
    }
    t = threading.Thread(target=_dispatch_task, args=("/v1/messages/email", payload), daemon=True)
    t.start()
