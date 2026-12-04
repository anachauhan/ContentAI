# 🤖 AI Content Generator

🚀 **Live Demo:** [Try AI Content Generator](https://aicontentgen-five.vercel.app)

A modern web application that transforms a single topic into a **blog article**, **LinkedIn post**, and **concise summary** using Google Gemini AI. Built with Flask and a clean, responsive UI for fast and efficient content creation.

---

## ✨ Features

* Generate **Blog Articles** (300–500 words, well-structured)
* Create **LinkedIn-ready posts** (engaging and formatted)
* Get **Key Summaries** (clear bullet points)
* **Single API call** for optimized performance
* **Clean, minimal UI** with soft pastel design
* Fully **responsive** (desktop + mobile)

---

## 🧰 Tech Stack

| Layer    | Technology                           |
| -------- | ------------------------------------ |
| Backend  | Python, Flask                        |
| AI       | Google Gemini API (gemini-2.5-flash) |
| Frontend | HTML, CSS, JavaScript                |
| Config   | python-dotenv                        |

---

## 📁 Project Structure

```
ai_content_app/
├── app.py
├── services/
│   ├── generator.py
│   └── __init__.py
├── templates/
│   └── index.html
├── static/
│   ├── style.css
│   └── script.js
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## 🚀 Getting Started

### 1. Clone Repository

```bash
git clone <your-repo-url>
cd ai_content_app
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

### 3. Activate Environment

**Windows**

```bash
venv\Scripts\activate
```

**macOS/Linux**

```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the root directory:

```
GEMINI_API_KEY=your_api_key_here
```

---

### 6. Run Application

```bash
python app.py
```

---

## 🔄 Usage

1. Enter a topic (e.g., *"AI in Education"*)
2. Click **Generate**
3. View:

   * Blog Article
   * LinkedIn Post
   * Summary
4. Copy content instantly

---

## ⚙️ Configuration

| Variable         | Description                    |
| ---------------- | ------------------------------ |
| `GEMINI_API_KEY` | Required. Your Gemini API key  |
| `PORT`           | Default: 5000                  |
| `FLASK_DEBUG`    | Enable debug mode (true/false) |

---

## 🔐 Security

* API keys stored in `.env` (never committed)
* `.env` excluded via `.gitignore`
* `.env.example` provided for setup reference
* No secrets exposed in code

---

## 🚀 Future Improvements

* Tone & style customization
* Content history
* Multi-platform support (Twitter, Instagram)
* Deployment (Render / Railway)

---

## 👩‍💻 Author

**Ananya Chauhan**
✨ Made using Gemini AI

---
