# CTFHint — AI-powered CTF coach

> Get progressive hints for CTF challenges without spoiling the answer.

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![Flask](https://img.shields.io/badge/Flask-3.0-black?style=flat-square&logo=flask)
![OpenRouter](https://img.shields.io/badge/AI-OpenRouter-purple?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

---

## What is CTFHint?

CTFHint is an AI-powered web app that helps you solve CTF challenges without handing you the answer. It gives you **3 progressive hints** — from a gentle nudge to a near-solution — so you actually learn while playing.

Built for:
- CTF beginners stuck on OverTheWire, TryHackMe, HackTheBox
- Students learning ethical hacking
- Security professionals brushing up on skills

---

## Features

### Free tier
- 3 hints per day
- Auto-detects challenge category (web, crypto, forensics, pwn, OSINT, stego...)
- 3-level progressive hint system:
  - **Hint 1** — Nudge: general direction
  - **Hint 2** — Direction: specific technique to explore
  - **Hint 3** — Near-solution: one step away
- Suggested tools per challenge
- Learning resources

### Pro tier *(coming soon — $7/month)*
- Unlimited hints
- Full step-by-step walkthroughs
- Save challenge history

---

## Quick start

```bash
# 1. Clone the repo
git clone https://github.com/Brissupper/ctfhint.git
cd ctfhint

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
copy .env.example .env       # Windows
# cp .env.example .env       # Linux/Mac
# Edit .env and add your OpenRouter API key

# 5. Run
python app.py
```

Open http://localhost:5000

---

## Configuration

Get a **free** API key at https://openrouter.ai — no credit card required.

```env
OPENROUTER_API_KEY=your_key_here
OPENROUTER_MODEL=google/gemma-2-9b-it:free
SECRET_KEY=any-random-string
```

### Free model options
| Model | Speed | Quality |
|-------|-------|---------|
| `google/gemma-2-9b-it:free` | Fast | Great |
| `meta-llama/llama-3.1-8b-instruct` | Fast | Great |
| `mistralai/mistral-7b-instruct:free` | Very fast | Good |

---

## Tech stack

- **Backend** — Python 3.10+, Flask
- **AI** — OpenRouter API (free models, no credit card needed)
- **Frontend** — Vanilla HTML/CSS/JS, dark hacker aesthetic
- **Deployment** — Render.com (free tier)

---

## Development tips

```bash
# Toggle pro mode for testing walkthroughs (dev only)
GET http://localhost:5000/dev/toggle-pro

# Check usage status
GET http://localhost:5000/api/status
```

---

## Roadmap

- [x] Progressive 3-level hint system
- [x] Category auto-detection
- [x] Free tier rate limiting
- [x] Pro tier gating
- [ ] Stripe subscription ($7/month)
- [ ] User accounts + saved history
- [ ] TryHackMe / HackTheBox challenge database
- [ ] Discord bot
- [ ] Chrome extension

---

## License

MIT — use it, modify it, sell it.

---

Built by [@Brissupper](https://github.com/Brissupper)
