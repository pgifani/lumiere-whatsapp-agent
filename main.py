"""
main.py  —  Lumière & Co. WhatsApp AI Support Agent  |  CLI Runner

Run:
    python main.py
    python main.py --name "Sarah"    # optional: set customer name for log

Environment:
    ANTHROPIC_API_KEY must be set (see .env.example)
"""

import argparse
import sys
from dotenv import load_dotenv
from agent import AgentSession

# ── ANSI colour codes for a cleaner CLI ───────────────────────────────────────
RESET   = "\033[0m"
BOLD    = "\033[1m"
GREEN   = "\033[92m"
CYAN    = "\033[96m"
YELLOW  = "\033[93m"
RED     = "\033[91m"
GREY    = "\033[90m"
MAGENTA = "\033[95m"

DIVIDER = GREY + "─" * 60 + RESET


def banner():
    print(f"""
{MAGENTA}{BOLD}
  ██╗     ██╗   ██╗███╗   ███╗██╗███████╗██████╗ ███████╗
  ██║     ██║   ██║████╗ ████║██║██╔════╝██╔══██╗██╔════╝
  ██║     ██║   ██║██╔████╔██║██║█████╗  ██████╔╝█████╗  
  ██║     ██║   ██║██║╚██╔╝██║██║██╔══╝  ██╔══██╗██╔══╝  
  ███████╗╚██████╔╝██║ ╚═╝ ██║██║███████╗██║  ██║███████╗
  ╚══════╝ ╚═════╝ ╚═╝     ╚═╝╚═╝╚══════╝╚═╝  ╚═╝╚══════╝
{RESET}
  {CYAN}& Co.{RESET}  {GREY}— Artisan Candles & Home Fragrance{RESET}
  {GREY}WhatsApp AI Support Agent  |  Powered by Claude{RESET}
""")


def print_agent(text: str):
    print(f"\n{GREEN}{BOLD}🕯 Lumière & Co.{RESET}  {text}\n")


def print_escalation(reason: str):
    print(f"\n{YELLOW}{BOLD}⚠  ESCALATION FLAGGED:{RESET} {reason}")
    print(f"{YELLOW}   → This message will be logged for the human agent.{RESET}\n")


def print_faq_suggestion(q: str):
    print(f"\n{CYAN}💡 NEW FAQ SUGGESTION:{RESET} {q}\n")


def main():
    load_dotenv()

    parser = argparse.ArgumentParser(description="Lumière & Co. WhatsApp AI Agent")
    parser.add_argument("--name", default="Customer", help="Customer name for log")
    args = parser.parse_args()

    banner()
    print(DIVIDER)
    print(f"{GREY}  Session started for: {BOLD}{args.name}{RESET}")
    print(f"{GREY}  Type  {BOLD}exit{RESET}{GREY} or  {BOLD}quit{RESET}{GREY}  to end the session and save the log.{RESET}")
    print(DIVIDER + "\n")

    session = AgentSession(customer_name=args.name)

    # ── welcome message ───────────────────────────────────────────────────────
    welcome = (
        "Hi there! 👋 Welcome to Lumière & Co. "
        "I'm here to help with any questions about our candles and home fragrance. "
        "What can I do for you today?"
    )
    print_agent(welcome)

    # ── main chat loop ────────────────────────────────────────────────────────
    while True:
        try:
            user_input = input(f"{CYAN}{BOLD}{args.name}:{RESET}  ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n")
            user_input = "exit"

        if not user_input:
            continue

        if user_input.lower() in ("exit", "quit", "bye", "q"):
            print(f"\n{GREY}Ending session…{RESET}")
            break

        # ── get agent reply ───────────────────────────────────────────────────
        try:
            reply = session.reply(user_input)
        except Exception as e:
            print(f"{RED}Agent error: {e}{RESET}")
            continue

        # ── detect and surface special flags to the operator ─────────────────
        last_log = session.log_entries[-1]

        if last_log["escalated"]:
            escalation_reason = session.escalations[-1]["reason"]
            print_escalation(escalation_reason)

        if last_log["faq_suggested"]:
            print_faq_suggestion(last_log["faq_suggested"])

        print_agent(reply)

    # ── end of session summary ────────────────────────────────────────────────
    summary  = session.summarise()
    log_path = session.save_log()

    print(DIVIDER)
    print(f"\n{BOLD}📋  SESSION SUMMARY{RESET}")
    print(f"  Customer       : {summary['customer_name']}")
    print(f"  Exchanges      : {summary['total_exchanges']}")
    print(f"  Escalations    : {RED if summary['escalations'] else GREY}"
          f"{len(summary['escalations'])}{RESET}")
    print(f"  FAQ Suggestions: {CYAN if summary['faq_suggestions'] else GREY}"
          f"{len(summary['faq_suggestions'])}{RESET}")
    print(f"  Log saved to   : {GREY}{log_path}{RESET}")

    if summary["escalations"]:
        print(f"\n{YELLOW}{BOLD}  Escalations to review:{RESET}")
        for i, esc in enumerate(summary["escalations"], 1):
            print(f"  {i}. [{esc['timestamp']}] {esc['reason']}")

    if summary["faq_suggestions"]:
        print(f"\n{CYAN}{BOLD}  Suggested new FAQ entries:{RESET}")
        for i, faq in enumerate(summary["faq_suggestions"], 1):
            print(f"  {i}. {faq}")

    print(f"\n{MAGENTA}Thank you for using Lumière & Co. Support Agent! 🕯{RESET}\n")


if __name__ == "__main__":
    main()
