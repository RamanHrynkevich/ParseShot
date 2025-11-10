# 📸 ParseShot — Screenshot Parser with LLM

**ParseShot** is a lightweight PyQt6 desktop app that captures screenshots and automatically extracts structured data using an LLM (Groq API).  
It helps you turn visual data — job listings, LinkedIn posts, dashboards, etc. — into structured tables with just one click.

---

## 🚀 Features

- 📸 Capture any area of your screen  
- 🖼️ Instant screenshot preview inside the app  
- 🤖 Smart text-to-structure extraction using **Groq LLM**  
- 🧩 Customizable extraction fields (e.g., `company, position, salary`)  
- 🕒 Automatically adds `parsed_time` — extraction timestamp  
- ➕ Supports additional user-defined fields (left empty for later filling)  
- 💾 Stores data directly into an Excel file  
- ⚙️ Persistent settings (auto-loaded from `config.json`)  
- 🪟 Clean, scrollable PyQt6 interface  

---

## 🧰 Tech Stack

| Component | Purpose |
|------------|----------|
| **Python 3.12+** | Core language |
| **PyQt6** | Graphical user interface |
| **Pillow (PIL)** | Image handling and screenshot preview |
| **Groq API** | LLM for text extraction and field mapping |
| **ExcelStorage** | Local structured data storage |

---

## ⚙️ Configuration

Your configuration is saved automatically in `config.json` after the first setup.

| Field | Description |
|--------|--------------|
| **Groq API Key** | Your Groq API key for LLM processing |
| **Google Vision Key** | Your OCR key for text extraction from images |
| **Source** | Name of the platform or content source (e.g., LinkedIn, Pracuj.pl) |
| **Fields for LLM** | Comma-separated list of target fields to extract |
| **Additional Fields** | Custom fields added empty to the final Excel |

🧠 **Final order in Excel or JSON output:**

[Extracted fields] → parsed_time → [User additional fields]


---


## 🖱️ How It Works

Before using ParseShot for the first time, you need to **obtain and configure your API keys**:

1. **Google Vision API Key** — for Optical Character Recognition (OCR).  
   Get one at: [https://console.cloud.google.com/apis/credentials](https://console.cloud.google.com/apis/credentials)

2. **Groq API Key** — for the LLM-based text extraction.  
   Sign up and get your key at: [https://console.groq.com/](https://console.groq.com/)

Then:

1. Launch the app  
2. Open **Settings** from the menu  
3. Paste your API keys and define the fields for extraction  
4. Click **Take Screenshot** and select a region on your screen  
5. The image preview will appear  
6. ParseShot performs OCR → sends text to Groq LLM → gets structured data  
7. Results are shown in the app and saved automatically to Excel  

---

## 🧑‍💻 Example

**Settings Example:**

Source: LinkedIn
Fields for LLM: Name, Position, Company
Additional Fields: Email, Comments


**Result Table:**

| Name | Position | Company | parsed_time | Email | Comments |
|------|-----------|----------|--------------|--------|-----------|
| Alice Johnson | Software Engineer | OpenAI | 2025-11-06 20:47:13 |  |  |

---

## ⚡ Quick Start Guide

### 1️⃣ Clone the repository

```bash
git clone https://github.com/<your_username>/ParseShot.git
cd ParseShot

2️⃣ Create and activate a virtual environment

python -m venv venv
source venv/bin/activate  # macOS / Linux
venv\Scripts\activate     # Windows

3️⃣ Install dependencies

pip install -r requirements.txt

4️⃣ Run the application

python main.py

5️⃣ Configure and start parsing

    Open Settings

    Enter your Groq API Key and field lists

    Click Take Screenshot

    ParseShot will:

        Capture your screen area

        Perform OCR (if enabled)

        Send text to LLM

        Save results into Excel

📂 Project Structure

ParseShot/
│
├── main.py                # Entry point
├── ui.py                  # PyQt6 interface
├── screenshot.py          # Screenshot capture logic
├── ocr_service.py         # OCR handler
├── llm_service.py         # LLM (Groq) integration
├── excel_storage.py       # Excel export logic
├── config.json            # Saved user configuration
└── requirements.txt       # Dependencies list

🪄 Planned Improvements

    📤 Add the ability to save data from more than 1 screenshot for 1 vacancy (document).

🧩 Integration Ideas

    Add email integration for automatic tracking of job application statuses.
    
    Google Calendar integration.

📝 License

This project is released for educational and non-commercial use.
For commercial use or integration, please contact the author.

💬 Author

Raman Hrynkevich
📍 Based in Poland
🔗 LinkedIn

📧 hrynkevichr@gmail.com
