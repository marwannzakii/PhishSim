# 🎣 PhishSim — Phishing Attack Simulator

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-2.0+-000000?style=for-the-badge&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**A full-featured phishing simulation platform for authorized security awareness testing.**

*Automate phishing campaigns · Track email opens, link clicks & credential submissions · Measure organizational security posture*

[Features](#-features) · [Installation](#-installation) · [Usage](#-usage) · [Architecture](#-architecture) · [Security Concepts](#-security-concepts) · [Screenshots](#-screenshots)

</div>

---

> ⚠️ **DISCLAIMER**: This tool is designed for **AUTHORIZED security awareness testing only**.
> Unauthorized use against individuals without explicit written consent is **illegal and unethical**.
> Always obtain proper written authorization before conducting any phishing simulations.

---

## 🚀 Features

### Core Capabilities
| Feature | Description |
|---------|-------------|
| 📊 **Real-time Dashboard** | Campaign overview with stat cards and phishing funnel visualization |
| 🚀 **Campaign Management** | Create, launch, monitor, and export phishing simulation campaigns |
| 📦 **Template Library** | 5 pre-built phishing scenarios ready to deploy with one click |
| 🔗 **URL Cloner** | Automatically clone any login page and weaponize it for credential capture |
| 📈 **Funnel Analytics** | Sent → Opened → Clicked → Submitted metrics with Chart.js visualization |
| 📁 **CSV Export** | Export campaign results for reporting and compliance documentation |

### Tracking & Capture
| Feature | Technique |
|---------|-----------|
| 📬 **Email Open Tracking** | Invisible 1x1 GIF tracking pixel injected before `</body>` |
| 👆 **Link Click Tracking** | Unique UUID-based tracking URLs per target for attribution |
| 🔑 **Credential Harvesting** | Form action rewriting to capture POST data (username, password, IP) |
| ⚠️ **Awareness Training** | Educational page shown after credential submission |

### Pre-built Phishing Templates
| Template | Social Engineering Tactic |
|----------|--------------------------|
| 🏢 Microsoft 365 — Password Expiry | **Urgency** — "Expires in 24 hours" |
| 🔒 Google — Security Alert | **Fear** — "Unauthorized sign-in from Moscow" |
| 💼 LinkedIn — Connection Request | **Curiosity** — "Senior Recruiter wants to connect" |
| 🖥️ IT Department — Password Change | **Authority** — "Mandatory compliance requirement" |
| 📦 DHL — Package Delivery | **Expectation** — "Your package requires action" |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Python 3.10+, Flask, SQLAlchemy ORM |
| **Database** | SQLite (zero configuration) |
| **Frontend** | HTML5, CSS3 (custom dark theme), Vanilla JavaScript |
| **Charts** | Chart.js for funnel visualization |
| **Auth** | Flask-Login with PBKDF2-SHA256 password hashing |
| **Email** | SMTP with STARTTLS (configurable per campaign) |

---

## 📦 Installation

### Prerequisites
- Python 3.10 or higher
- A Gmail account with [App Password](https://myaccount.google.com/apppasswords) (for sending emails)

### Setup

```bash
# Clone the repository
git clone https://github.com/marwannzakii/PhishSim.git
cd PhishSim

# Create virtual environment
python -m venv venv
venv\Scripts\activate       # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

**Default credentials**: `admin` / `admin`

---

## 📖 Usage

### Quick Start (One-Click Template Deployment)

1. **Login** → `admin` / `admin`
2. **Email Templates** → **📦 Template Library** → **⚡ Use This Template**
   - This auto-creates both the email template AND matching landing page
3. **Targets** → Create a group → Add your test email address
4. **Campaigns** → **+ New Campaign** → Fill in:
   - Select your template, landing page, and target group
   - Configure SMTP: `smtp.gmail.com` / port `587` / your Gmail / App Password
5. **🚀 Launch Campaign** → Check your inbox!

### Manual Template Creation

#### Email Template Variables
| Variable | Description |
|----------|-------------|
| `{{first_name}}` | Target's first name |
| `{{last_name}}` | Target's last name |
| `{{email}}` | Target's email address |
| `{{phishing_url}}` | Unique tracking link (auto-generated per target) |

#### Landing Page Variables
| Variable | Description |
|----------|-------------|
| `{{submit_url}}` | Credential capture endpoint (auto-generated per target) |

### CSV Target Import
```csv
email,first_name,last_name
john.doe@company.com,John,Doe
jane.smith@company.com,Jane,Smith
```

### Monitoring Results
The campaign results page displays:
- **4 stat cards**: Sent / Opened / Clicked / Submitted
- **Funnel chart**: Visual conversion at each stage
- **Target table**: Per-individual status timeline
- **Captured credentials**: Username, password, IP, timestamp

---

## 🏗️ Architecture

### Project Structure
```
PhishSim/
├── app.py                      # Flask app factory — entry point
├── config.py                   # Configuration (DB path, base URL, secret key)
├── requirements.txt            # Python dependencies
│
├── models/
│   └── models.py               # 9 SQLAlchemy models (Campaign, Target, etc.)
│
├── routes/
│   ├── auth.py                 # Login/logout with Flask-Login
│   ├── campaigns.py            # Campaign CRUD + launch + CSV export
│   ├── templates_routes.py     # Email templates + template library
│   ├── landing.py              # Landing pages + URL cloner
│   ├── targets.py              # Target groups + CSV import
│   └── tracking.py             # ⭐ Core: open/click/submit tracking
│
├── services/
│   ├── email_sender.py         # SMTP engine with personalization
│   ├── template_library.py     # 5 pre-built phishing scenarios
│   ├── url_cloner.py           # Website mirroring + form action rewriting
│   └── report_generator.py     # CSV report generation
│
├── templates/                  # Jinja2 HTML templates (12 pages)
│   ├── base.html               # Shared layout (sidebar + topbar)
│   ├── dashboard.html          # Stats overview
│   ├── awareness.html          # Post-phishing education page
│   ├── campaigns/              # list, create, results
│   ├── email_templates/        # list, editor, library
│   ├── landing_pages/          # list, editor
│   └── targets/                # list, view_group
│
└── static/
    ├── css/style.css           # Dark theme design system (800+ lines)
    └── js/app.js               # Counter animations, auto-dismiss alerts
```

### Database Schema
```
User ──────────────────────────────────────────────────────────
Campaign ──→ EmailTemplate
         ──→ LandingPage
         ──→ TargetGroup ──→ Target (many)
         ──→ CampaignTarget (per-victim tracking) ──→ CapturedCredential
                                                  ──→ EventLog
```

### Tracking Flow
```
1. SEND    → SMTP delivers personalized email with tracking pixel + unique link
2. OPEN    → Email client loads pixel → GET /track/open/<token> → log timestamp
3. CLICK   → Target clicks link → GET /track/click/<token> → serve fake login page
4. SUBMIT  → Target enters creds → POST /track/submit/<token> → capture + redirect
```

---

## 🔐 Security Concepts Demonstrated

| Concept | Implementation | Pentesting Relevance |
|---------|---------------|---------------------|
| **Tracking Pixels** | 1x1 transparent GIF web beacon | Email intelligence gathering |
| **Credential Harvesting** | Form action rewriting to capture POST data | Core phishing technique |
| **Email Spoofing** | Custom `From` headers via SMTP | Sender impersonation |
| **Website Cloning** | HTML download + URL rewriting + form weaponization | Landing page preparation |
| **Spear Phishing** | Per-target email personalization with `{{variables}}` | Targeted social engineering |
| **Social Engineering** | Templates using urgency, fear, authority, curiosity | Cialdini's principles of influence |
| **Password Hashing** | PBKDF2-SHA256 for admin credentials | Secure credential storage |
| **Session Management** | Flask-Login with signed session cookies | Authentication security |
| **Security Awareness** | Post-capture education page | Defensive security training |

---

## 📸 Screenshots

### Dashboard
*Real-time campaign overview with stat cards and recent campaign tracking*

### Template Library
*One-click deployment of 5 pre-built phishing scenarios with matching landing pages*

### Campaign Results
*Phishing funnel visualization with per-target attribution and captured credentials*

---

## ⚖️ Legal & Ethical Use

This tool is intended for:
- ✅ **Authorized** security awareness testing within organizations
- ✅ **Educational** purposes to understand phishing attack mechanics
- ✅ **Red team** engagements with proper scope and written authorization

**NEVER** use this tool:
- ❌ Against individuals without their organization's written consent
- ❌ For malicious purposes or unauthorized access
- ❌ To actually steal or misuse credentials

---

## 📝 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

<div align="center">

**Built by [Marwan Zaki](https://github.com/marwannzakii)** | Penetration Tester & Security Researcher

</div>
