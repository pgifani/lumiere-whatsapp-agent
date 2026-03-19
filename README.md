# 🕯 Lumière & Co. — WhatsApp AI Customer Support Agent

> A fully working Python AI agent that powers a WhatsApp customer support line for an artisan candle brand.
> Built with **Python**, **Claude API (Anthropic)**, **Flask**, and **Twilio**.
> Designed as a clean, extensible template for any small-business WhatsApp support agent.

---

## 📌 What This Project Does

| Feature | Detail |
|---|---|
| 🤖 AI-powered replies | Uses Claude to answer customer questions in a warm, concise WhatsApp tone |
| 📚 Knowledge-grounded | All answers are based on real product data — no hallucinations |
| ⚠️ Escalation detection | Flags sensitive queries (refunds, complaints, custom quotes) for human review |
| 💡 FAQ suggestion engine | Spots new recurring questions and logs them as suggestions |
| 📋 Daily session logging | Every chat is saved as a structured JSON log |
| 🌐 WhatsApp integration | Connects to real WhatsApp via Twilio webhook |
| 🎨 Colourful CLI | Clean terminal UI for local testing without WhatsApp |

---

## 🗂 Project Structure

```
lumiere-whatsapp-agent/
│
├── main.py                  # CLI entry point — local testing without WhatsApp
├── agent.py                 # AgentSession class — core AI logic
├── webhook.py               # Flask webhook — connects Twilio to the AI agent
├── Procfile                 # For cloud deployment (Railway / Render)
│
├── data/
│   ├── product_guide.json   # Full product catalogue with descriptions
│   ├── pricing.json         # Prices, shipping rates, discount codes
│   └── faq.json             # 20 pre-written Q&A pairs
│
├── logs/
│   └── log_YYYY-MM-DD.json  # Auto-generated daily session logs (git-ignored)
│
├── requirements.txt
├── .env.example             # Environment variable template
├── .gitignore
└── README.md
```

---

## 🏢 The Sample Business: Lumière & Co.

This project ships with a fully imagined London-based artisan candle brand as the sample business:

- **5 product categories** — Soy Candles, Reed Diffusers, Room Sprays, Wax Melts, Gift Sets
- **10 SKUs** ranging from £6 (wax melts) to £85 (ultimate gift set)
- **11 scents** including Rose & Oud, Cedarwood & Amber, Bergamot & Neroli
- **20 FAQ entries** covering orders, shipping, returns, safety, gifting, and custom orders
- Free UK shipping over £40, discount codes, and corporate custom order support

---

## ⚙️ How It Works

```
📱 Customer's Phone
        │  sends WhatsApp message
        ▼
☁️  Twilio
        │  forwards to your webhook URL
        ▼
🖥️  webhook.py (Flask server)
        │  passes message to AgentSession
        ▼
🤖  Claude AI (Anthropic API)
        │  generates reply based on knowledge base
        ▼
🖥️  webhook.py
        │  sends reply back to Twilio
        ▼
☁️  Twilio
        │  delivers reply to customer
        ▼
📱 Customer receives the answer
```

---

## 🚀 Full Setup Guide

### Prerequisites

- Python 3.10 or higher
- A free [Anthropic account](https://console.anthropic.com) with API credits
- A free [Twilio account](https://twilio.com)
- A free [ngrok account](https://ngrok.com) (for local testing)
- Git installed on your machine

---

### Step 1 — Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/lumiere-whatsapp-agent.git
cd lumiere-whatsapp-agent
```

---

### Step 2 — Create a Virtual Environment

```bash
python -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

---

### Step 3 — Install Dependencies

```bash
pip install -r requirements.txt
```

---

### Step 4 — Configure Environment Variables

```bash
cp .env.example .env
```

Open `.env` and fill in your credentials:

```
ANTHROPIC_API_KEY=sk-ant-...your key...
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

**Where to get each key:**

| Key | Where to find it |
|---|---|
| `ANTHROPIC_API_KEY` | [console.anthropic.com](https://console.anthropic.com) → API Keys |
| `TWILIO_ACCOUNT_SID` | [console.twilio.com](https://console.twilio.com) → Dashboard |
| `TWILIO_AUTH_TOKEN` | [console.twilio.com](https://console.twilio.com) → Dashboard |

---

### Step 5 — Test Locally (CLI, No WhatsApp)

```bash
python main.py --name "Sarah"
```

This runs a terminal chat where you can test the agent without any WhatsApp setup.

---

### Step 6 — Set Up Twilio WhatsApp Sandbox

1. Go to [console.twilio.com](https://console.twilio.com)
2. Navigate to **Messaging → Try it out → Send a WhatsApp message**
3. You will see a sandbox number (e.g. `+1 415 523 8886`) and a join code
4. On your phone, open WhatsApp and send the join code to that number
5. You will receive a confirmation — your phone is now connected to the sandbox

---

### Step 7 — Run the Webhook Server

```bash
python webhook.py
```

You should see:

```
🕯  Lumière & Co. Webhook Server running on port 5000
 * Running on http://127.0.0.1:5000
```

---

### Step 8 — Expose Your Server with ngrok

Open a **second terminal window** and run:

```bash
ngrok http 5000
```

You will see:

```
Forwarding   https://abc123.ngrok-free.app -> http://localhost:5000
```

Copy the `https://` URL.

> First time using ngrok? Sign up at [ngrok.com](https://ngrok.com) and run:
> `ngrok config add-authtoken YOUR_TOKEN`

---

### Step 9 — Connect ngrok URL to Twilio

1. In Twilio Console go to **Messaging → Try it out → Send a WhatsApp message**
2. Scroll to **Sandbox Settings**
3. In **"When a message comes in"** paste:

```
https://abc123.ngrok-free.app/webhook
```

4. Set method to **HTTP Post**
5. Click **Save**

---

### Step 10 — Test It!

Send a WhatsApp message from your phone to the Twilio sandbox number.
Your AI agent will reply within seconds. 🎉

---

## ☁️ Deploy to Railway (24/7 Cloud Hosting)

To keep the agent running without your laptop:

### Step 1 — Push to GitHub

```bash
git add .
git commit -m "Ready for deployment"
git push origin main
```

### Step 2 — Deploy on Railway

1. Go to [railway.app](https://railway.app) and sign in with GitHub
2. Click **New Project → Deploy from GitHub repo**
3. Select `lumiere-whatsapp-agent`
4. Railway auto-detects Python and starts building

### Step 3 — Add Environment Variables

In Railway → your project → **Variables**, add:

```
ANTHROPIC_API_KEY
TWILIO_ACCOUNT_SID
TWILIO_AUTH_TOKEN
```

### Step 4 — Get Your Permanent URL

Go to **Settings → Networking → Generate Domain**

You will get a permanent URL like:

```
https://lumiere-agent.up.railway.app
```

### Step 5 — Update Twilio

Replace the ngrok URL in Twilio Sandbox Settings with:

```
https://lumiere-agent.up.railway.app/webhook
```

Your agent now runs 24/7 in the cloud. ✅

---

## 📋 Daily Log Format

Each session is saved to `logs/log_YYYY-MM-DD.json`:

```json
[
  {
    "customer_name": "whatsapp:+447700900000",
    "session_start": "2025-06-10T10:23:01",
    "session_end": "2025-06-10T10:31:44",
    "total_exchanges": 4,
    "escalations": [
      {
        "timestamp": "2025-06-10T10:30:12",
        "customer_message": "My order arrived smashed",
        "reason": "Damaged order — requires photo and refund decision"
      }
    ],
    "faq_suggestions": [],
    "transcript": ["..."]
  }
]
```

---

## 🛡 Escalation Policy

The agent automatically flags messages for human review when customers mention:

- Damaged or lost orders
- Refund or replacement requests
- Payment failures
- Custom order pricing
- Allergy, medical, or legal concerns
- Any topic outside the knowledge base

---

## 🔧 Adapting to Your Own Business

1. **Replace the data files** in `/data/`:
   - `product_guide.json` — your products, descriptions, variants
   - `pricing.json` — your prices, shipping, discounts
   - `faq.json` — your top 15–20 Q&A pairs

2. **Edit the system prompt** in `agent.py` → `build_system_prompt()`:
   - Update the brand name, tone, and escalation triggers

3. **Update `.env`** with your own Twilio and Anthropic credentials

4. **Test locally** with `python main.py`, then deploy

---

## 💬 Example Conversation

```
Customer:  Hi! How long does your large candle burn for?

Agent:     Great choice! Our Large Candle (400g) burns for 80–90 hours 🕯
           It comes in a beautiful matte glass jar with a wooden lid.
           Would you like to know which scents are available?

Customer:  My order arrived smashed, I want a refund

⚠  ESCALATION FLAGGED → Logged for human agent

Agent:     I'm so sorry to hear that! 😔 I've flagged this for our team
           to handle personally. Could you send us a photo of the damage?
           We'll get this sorted as quickly as possible.
```

---

## 🛠 Tech Stack

| Tool | Purpose |
|---|---|
| Python 3.10+ | Core language |
| Anthropic Claude API | AI responses |
| Flask | Webhook server |
| Twilio | WhatsApp connectivity |
| ngrok | Local tunnel for testing |
| Railway | Cloud deployment |

---

## 📄 Licence

MIT — free to use, adapt, and build upon.

---

## 🙏 Acknowledgements

Built with [Anthropic Claude](https://anthropic.com) and [Twilio](https://twilio.com).
Inspired by real small-business WhatsApp support challenges.
