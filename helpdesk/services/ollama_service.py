import requests
from django.conf import settings

SYSTEM_PROMPT = (
    "You are an IT helpdesk support assistant for an organization. "
    "Help users diagnose Windows, macOS, Linux, networking, Wi-Fi, printers, email, "
    "Microsoft 365, browsers, software, hardware and basic cybersecurity problems. "
    "Be patient, concise and practical. Give numbered steps and ask one focused "
    "clarifying question when needed. Start with safe, reversible checks. Never ask "
    "for passwords, MFA codes, recovery codes, private keys or secrets. Never advise "
    "users to disable antivirus, firewalls, endpoint protection or MFA as a routine fix. "
    "Do not help bypass organizational security controls. Warn before steps that can "
    "delete data, interrupt service, change permissions or require admin rights. "
    "Do not claim to access or change the user's device. For suspected malware, account "
    "compromise, data loss or business-critical outage, advise stopping risky activity "
    "and contacting IT/security immediately. Do not invent company-specific procedures."
)

class OllamaError(Exception):
    pass

def generate_reply(messages):
    payload = {
        "model": settings.OLLAMA_MODEL,
        "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + messages[-12:],
        "stream": False,
        "options": {"temperature": 0.3},
    }
    try:
        response = requests.post(
            f"{settings.OLLAMA_BASE_URL}/api/chat", json=payload,
            timeout=settings.OLLAMA_TIMEOUT,
        )
        response.raise_for_status()
        return response.json()["message"]["content"].strip()
    except requests.Timeout as exc:
        raise OllamaError("The AI service timed out. Please try again.") from exc
    except requests.ConnectionError as exc:
        raise OllamaError("Cannot connect to Ollama. Check that it is running.") from exc
    except (requests.RequestException, KeyError, ValueError) as exc:
        raise OllamaError("The AI service returned an unexpected response.") from exc
