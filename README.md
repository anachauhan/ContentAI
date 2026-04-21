# 🤖 AI Content Generator

A beautiful, locally-runnable web application that turns any topic into a **blog article**, **LinkedIn post**, and **bullet-point summary** — powered by OpenAI GPT-4o mini and Flask.

---

## ✨ Features

- **Blog Article** — 300–500 word, professionally structured article with headings
- **LinkedIn Post** — Hook-led, emoji-spiced, hashtag-closed post ready to copy-paste
- **Key Summary** — 5 crisp bullet points distilling the core ideas
- **One-click Copy** — Copy each section to clipboard instantly
- **Soft Pastel UI** — Calming mint/teal design with smooth animations
- **Responsive** — Works on desktop and mobile

---

## 📁 Project Structure

```
ai_content_app/
├── venv/                  # Python virtual environment (not committed)
├── services/
│   └── generator.py       # OpenAI content generation logic
├── templates/
│   └── index.html         # Frontend HTML
├── static/
│   ├── style.css          # Design system & styles
│   └── script.js          # Frontend interactivity
├── app.py                 # Flask application & routes
├── .env                   # Your secret API key (not committed)
├── .env.example           # Template for .env
├── requirements.txt       # Python dependencies
└── README.md
```

---

## 🚀 Quick Start

### Step 1 — Prerequisites

Make sure you have **Python 3.9+** installed.

```bash
python --version
```

---

### Step 2 — Activate the Virtual Environment

**Windows (PowerShell):**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
venv\Scripts\activate.bat
```

**macOS / Linux:**
```bash
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt after activation.

---

### Step 3 — Install Dependencies

```bash
pip install -r requirements.txt
```

---

### Step 4 — Add Your OpenAI API Key

1. Copy the example env file:
   ```bash
   copy .env.example .env        # Windows
   cp .env.example .env          # macOS/Linux
   ```

2. Open `.env` and replace the placeholder:
   ```
   OPENAI_API_KEY=sk-...your-real-key-here...
   ```

   Get your key at → https://platform.openai.com/api-keys

---

### Step 5 — Run the App

```bash
python app.py
```

Open your browser and go to: **http://127.0.0.1:5000**

---

## 🔄 Usage

1. Type a topic in the input box (e.g. *"The Future of Remote Work"*)
2. Click **Generate Content** (or press `Enter`)
3. Watch the live loading steps as your content is crafted
4. Read your **Blog Article**, **LinkedIn Post**, and **Summary**
5. Click **⧉ Copy** on any card to copy to clipboard

---

## ⚙️ Configuration

| Variable        | Default | Description                          |
|-----------------|---------|--------------------------------------|
| `OPENAI_API_KEY`| —       | **Required.** Your OpenAI API key    |
| `PORT`          | `5000`  | Port the Flask server listens on     |
| `FLASK_DEBUG`   | `false` | Set to `true` for development mode   |

---

## 🛡️ Error Handling

| Scenario              | Behavior                                       |
|-----------------------|------------------------------------------------|
| Empty topic           | Inline form validation message                 |
| Invalid API key       | Clear 401 error message displayed              |
| Rate limit hit        | Friendly "try again in a moment" message       |
| Network/server error  | Generic error with the server's message        |

---

## 🧰 Tech Stack

| Layer    | Technology                    |
|----------|-------------------------------|
| Backend  | Python, Flask                 |
| AI       | OpenAI Python SDK (GPT-4o mini)|
| Config   | python-dotenv                 |
| Frontend | HTML5, Vanilla CSS, JavaScript|
| Fonts    | Google Fonts (Inter + Lora)   |

---

## 🔐 Security & GitHub Safety

### How secrets are protected

| Layer | Mechanism | Detail |
|---|---|---|
| Storage | `.env` file | Real key lives **only** here, on your machine |
| Loading | `python-dotenv` | `load_dotenv()` reads `.env` before app starts |
| Access | `os.getenv()` | Key fetched from environment, never hardcoded |
| Validation | Startup check | App exits with clear message if key is missing |
| Git | `.gitignore` | `.env` is blocked from ever being committed |
| Template | `.env.example` | Safe placeholder committed → guides collaborators |

### What is (and isn't) committed to Git

```
✅  Committed (safe):       ❌  Never committed:
    app.py                      .env              ← your real key
    services/generator.py       venv/             ← local packages
    templates/index.html        __pycache__/
    static/style.css            *.pyc
    static/script.js
    requirements.txt
    .env.example               ← placeholder only
    .gitignore
    README.md
```

### Validating your setup before pushing to GitHub

Run this quick checklist:

```bash
# 1. Confirm .env is gitignored (should print nothing if ignored)
git check-ignore -v .env

# 2. Make sure .env is NOT in staged files
git status

# 3. Verify .env.example has no real key
grep "OPENAI_API_KEY" .env.example
#    Expected output: OPENAI_API_KEY=your_openai_api_key_here
```

> **⚠ Warning:** If you accidentally committed a real key, rotate it immediately at https://platform.openai.com/api-keys — git history is permanent.

---

## 🧰 Tech Stack

| Layer    | Technology                    |
|----------|-------------------------------|
| Backend  | Python, Flask                 |
| AI       | OpenAI Python SDK (GPT-4o mini)|
| Config   | python-dotenv                 |
| Frontend | HTML5, Vanilla CSS, JavaScript|
| Fonts    | Google Fonts (Inter + Lora)   |

---

## 📝 Notes

- Content generation typically takes **10–20 seconds** depending on OpenAI load.
- GPT-4o mini is used for cost-efficiency; swap to `gpt-4o` in `generator.py` for higher quality.
- Use `/health` endpoint (`http://127.0.0.1:5000/health`) to verify the server config without revealing your key.

---

## 📄 License

MIT — feel free to use, modify, and share.
