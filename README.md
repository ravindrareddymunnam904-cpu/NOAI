# NOAI (No Limits AI) — Pro Developer & Visual Studio

NOAI is an AI-powered assistant designed for multi-language code generation (Python, Java, C++, C, Data Structures, HTML/CSS/JS, SQL), multi-level complexity scaling (Basic, Intermediate, Advanced), PDF report generation, and AI image synthesis.

## Features
- **Code Studio**: Generate clean, production-ready code with algorithmic complexity analysis and difficulty levels.
- **Image Studio**: Synthesize high-definition images using AI from custom prompts.
- **PDF Report Exporter**: Download structured, publication-ready PDF reports of generated code and analysis.
- **User Authentication**: Secure session-based authentication portal with login and registration.
- **Pro Dashboard UI**: Modern dark-mode interface built with Tailwind CSS, Highlight.js, and FontAwesome.

## Quick Start Guide

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment Variables**:
   Copy `.env.example` to `.env` and insert your Gemini API Key:
   ```bash
   cp .env.example .env
   ```

3. **Run Application**:
   ```bash
   python app.py
   ```

4. **Access Dashboard**:
   Open `http://127.0.0.1:5000` in your web browser.
   - Default Demo Credentials: `admin@noai.com` / `admin` (or register a new account).
