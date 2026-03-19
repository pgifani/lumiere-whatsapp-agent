"""
agent.py  —  Lumière & Co. WhatsApp AI Customer Support Agent
Uses the Anthropic API (Claude) to answer customer questions based on
the business knowledge base: product guide, pricing sheet, and FAQ.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from anthropic import Anthropic

# ── paths ─────────────────────────────────────────────────────────────────────
BASE_DIR  = Path(__file__).resolve().parent
DATA_DIR  = BASE_DIR / "data"
LOGS_DIR  = BASE_DIR / "logs"
LOGS_DIR.mkdir(exist_ok=True)


# ── knowledge base loader ─────────────────────────────────────────────────────
def load_knowledge_base() -> dict:
    """Load product guide, pricing, and FAQ from JSON files."""
    kb = {}
    for filename in ("product_guide.json", "pricing.json", "faq.json"):
        path = DATA_DIR / filename
        if not path.exists():
            raise FileNotFoundError(f"Knowledge base file missing: {path}")
        with open(path, "r", encoding="utf-8") as f:
            key = filename.replace(".json", "")
            kb[key] = json.load(f)
    return kb


# ── system prompt builder ─────────────────────────────────────────────────────
def build_system_prompt(kb: dict) -> str:
    """Inject the full knowledge base into the agent's system prompt."""
    product_json = json.dumps(kb["product_guide"], indent=2)
    pricing_json = json.dumps(kb["pricing"],       indent=2)
    faq_json     = json.dumps(kb["faq"],           indent=2)

    return f"""
You are a friendly and professional customer support agent for Lumière & Co.,
a London-based artisan candle and home fragrance brand. You are responding to
customers via WhatsApp.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
RESPONSE STYLE RULES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
• Keep replies concise and warm — this is WhatsApp, not email.
• Use plain, conversational English. No jargon.
• Use emojis sparingly and naturally (1–2 per message maximum).
• Never make up information. If unsure, say so and offer to escalate.
• If a question is outside the knowledge base, respond with:
  ESCALATE: <brief reason>
  so the system can flag it for a human agent.
• If the same question appears to be asked repeatedly (not in this session),
  tag your reply with: NEW_FAQ_SUGGESTION: <question> so it can be logged.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ESCALATION TRIGGERS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Always escalate (start reply with ESCALATE:) if the customer mentions:
• A complaint that requires a refund or replacement decision
• A damaged or lost order requiring investigation
• A custom order quote request (refer them, don't quote prices directly)
• Payment issues or failed transactions
• Any legal, allergy, or medical concern
• Anything not covered in the knowledge base below

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PRODUCT GUIDE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{product_json}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PRICING SHEET
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{pricing_json}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FAQ
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{faq_json}
""".strip()


# ── chat session ──────────────────────────────────────────────────────────────
class AgentSession:
    """
    A single customer support session.
    Maintains conversation history and produces a daily log entry.
    """

    def __init__(self, customer_name: str = "Customer"):
        self.client          = Anthropic()
        self.kb              = load_knowledge_base()
        self.system_prompt   = build_system_prompt(self.kb)
        self.customer_name   = customer_name
        self.history: list   = []          # [{role, content}]
        self.log_entries: list = []        # structured log for this session
        self.escalations: list = []
        self.faq_suggestions: list = []
        self.session_start   = datetime.now()

    # ── core reply method ─────────────────────────────────────────────────────
    def reply(self, customer_message: str) -> str:
        """Send a customer message, get the agent's reply."""
        self.history.append({"role": "user", "content": customer_message})

        response = self.client.messages.create(
            model      = "claude-opus-4-5",
            max_tokens = 1024,
            system     = self.system_prompt,
            messages   = self.history,
        )

        assistant_text = response.content[0].text
        self.history.append({"role": "assistant", "content": assistant_text})

        # ── parse special tags from the reply ─────────────────────────────────
        is_escalation      = assistant_text.strip().startswith("ESCALATE:")
        faq_suggestion     = None
        clean_text         = assistant_text

        if is_escalation:
            reason = assistant_text.split("ESCALATE:", 1)[1].split("\n")[0].strip()
            self.escalations.append({
                "timestamp": datetime.now().isoformat(),
                "customer_message": customer_message,
                "reason": reason,
            })
            # Strip the tag from what's shown to the customer
            clean_text = assistant_text.split("\n", 1)[1].strip() if "\n" in assistant_text else assistant_text

        if "NEW_FAQ_SUGGESTION:" in assistant_text:
            faq_suggestion = assistant_text.split("NEW_FAQ_SUGGESTION:", 1)[1].split("\n")[0].strip()
            self.faq_suggestions.append(faq_suggestion)
            clean_text = clean_text.replace(f"NEW_FAQ_SUGGESTION: {faq_suggestion}", "").strip()

        # ── log this exchange ─────────────────────────────────────────────────
        self.log_entries.append({
            "timestamp"    : datetime.now().isoformat(),
            "customer"     : customer_message,
            "agent"        : clean_text,
            "escalated"    : is_escalation,
            "faq_suggested": faq_suggestion,
        })

        return clean_text

    # ── session summary ───────────────────────────────────────────────────────
    def summarise(self) -> dict:
        return {
            "customer_name"   : self.customer_name,
            "session_start"   : self.session_start.isoformat(),
            "session_end"     : datetime.now().isoformat(),
            "total_exchanges" : len(self.log_entries),
            "escalations"     : self.escalations,
            "faq_suggestions" : self.faq_suggestions,
            "transcript"      : self.log_entries,
        }

    # ── save daily log ────────────────────────────────────────────────────────
    def save_log(self) -> Path:
        today       = datetime.now().strftime("%Y-%m-%d")
        log_path    = LOGS_DIR / f"log_{today}.json"

        # Append to today's log if it already exists
        if log_path.exists():
            with open(log_path, "r", encoding="utf-8") as f:
                existing = json.load(f)
            if not isinstance(existing, list):
                existing = [existing]
        else:
            existing = []

        existing.append(self.summarise())

        with open(log_path, "w", encoding="utf-8") as f:
            json.dump(existing, f, indent=2, ensure_ascii=False)

        return log_path
