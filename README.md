# 🚗 Intelligent ANPR & AI-Powered Parking Management System

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-2.x-000000?style=for-the-badge&logo=flask&logoColor=white)
![Groq AI](https://img.shields.io/badge/Groq_AI-LLaMA_3.2_Vision-f34f29?style=for-the-badge&logo=openai&logoColor=white)
![Mailjet](https://img.shields.io/badge/Mailjet-Email_API-ff5252?style=for-the-badge&logo=mailgun&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)

An intelligent, cloud-integrated **Automatic Number Plate Recognition (ANPR)** and **Parking Access Control System**. By fusing **Groq Vision AI**, **Mailjet Real-Time Notifications**, **Flask Backend**, and **SSH Tunneling (Serveo)**, this system replaces physical guarding and manual entry tickets with a 100% automated, software-defined security layer.

---

## 📑 Table of Contents
- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [Real-Time Verification Workflow](#-real-time-verification-workflow)
- [Database Schema](#-database-schema)
- [Technology Stack](#-technology-stack)
- [Project Directory Structure](#-project-directory-structure)
- [Installation & Setup Guide](#-installation--setup-guide)
- [Environment Configuration](#-environment-configuration)
- [Remote Access via Tunneling](#-remote-access-via-tunneling)
- [Author & License](#-author--license)

---

## ✨ Key Features

- 🤖 **AI-Driven Vision OCR**: Integrates Groq API with the state-of-the-art `llama-3.2-90b-vision-preview` model for rapid, high-accuracy automatic number plate extraction from camera frames.
- 🔐 **Real-Time Owner Authorization Loop**: When an unrecognized or guest vehicle approaches, an automated email verification link is sent to the registered owner's mobile device. Entry is granted only upon explicit remote authorization.
- 🅿️ **Dynamic Slot Allocation**: Automatically checks available parking slots, manages live parking sessions, and assigns available spots in real-time.
- 💸 **Automated Exit Billing**: Calculates parking session durations, applies tiered pricing models (e.g., complimentary window followed by hourly rates), releases slots, and generates audit receipts.
- 🛡️ **Role-Based Access Control (RBAC)**: Dedicated interfaces and permission levels for System Administrators, Operators, and Vehicle Owners.
- 📊 **Comprehensive Audit Logging**: Logs security events, login attempts, entry approvals, vehicle overrides, and financial transactions with user accountability.
- 🌐 **Remote Tunneling Integration**: Built-in support for Serveo SSH tunneling, allowing remote devices outside the local network to securely approve entry requests via public URLs.

---

## 🏗️ System Architecture

```mermaid
graph TD
    User[User / Vehicle Owner] -- Public URL --> Internet
    Admin[Administrator / Guard] -- Dashboard --> LocalApp
    Internet -- Tunneled Request --> Serveo[Serveo Tunnel Endpoint]
    Serveo -- Forwarding --> LocalApp[Flask Application :5000]
    
    subgraph "Local Execution Environment"
        LocalApp --> DB[(SQLite Database)]
        LocalApp -- Rendering --> Templates[Jinja2 / HTML5 / Bootstrap 5]
    end
    
    subgraph "Cloud Integration Services"
        LocalApp -- Image Payload --> Groq[Groq AI Vision API]
        LocalApp -- SMTP/REST --> Mailjet[Mailjet Email Service]
    end
    
    Groq -- Extracted Plate Text --> LocalApp
    Mailjet -. Verification Link .-> User
```

---

## 🔄 Real-Time Verification Workflow

```mermaid
sequenceDiagram
    participant Cam as Camera / Upload
    participant Sys as ANPR Flask App
    participant DB as SQLite DB
    participant AI as Groq Vision API
    participant Owner as Vehicle Owner (Remote)
    
    Cam->>Sys: Capture / Upload Vehicle Image
    Sys->>AI: Send Image to LLaMA 3.2 Vision Model
    AI-->>Sys: Return Extracted Plate Number
    Sys->>DB: Query Vehicle & Registered Owner
    
    alt Registered Vehicle & Verified Owner
        Sys->>Owner: Dispatch "Entry Verification Link" via Mailjet
        Note right of Sys: Link routed via Serveo Public URL
        Owner->>Sys: Clicks "ALLOW ENTRY" on Mobile
        Sys->>DB: Validate Token & Allocate Parking Slot
        Sys-->>Cam: Display "ACCESS GRANTED" & Open Barrier
    else Unregistered Vehicle
        Sys-->>Cam: Display "ACCESS DENIED / REDIRECT TO REGISTRATION"
    end
```

---

## 🗄️ Database Schema

```mermaid
erDiagram
    USER ||--o{ VEHICLE : owns
    USER ||--o{ AUDIT_LOG : triggers
    VEHICLE ||--o{ APPROVAL : requires
    VEHICLE ||--o{ PARKING_SESSION : has
    PARKING_SLOT ||--o{ PARKING_SESSION : hosts
    PARKING_SESSION ||--|| PARKING_BILL : generates

    USER {
        int id PK
        string email
        string password_hash
        string role
        boolean is_verified
    }
    VEHICLE {
        int id PK
        string number_plate
        string driver_name
        string driver_email
        int owner_id FK
    }
    PARKING_SESSION {
        int id PK
        datetime entry_time
        datetime exit_time
        string status
        int vehicle_id FK
        int slot_id FK
    }
    PARKING_SLOT {
        int id PK
        string slot_number
        boolean is_occupied
    }
    PARKING_BILL {
        int id PK
        float amount
        string status
        int session_id FK
    }
```

---

## 🛠️ Technology Stack

| Category | Technology | Usage Description |
| :--- | :--- | :--- |
| **Backend Framework** | Python 3.9+ / Flask | Micro-framework handling MVC logic, routing, and APIs |
| **Database & ORM** | SQLite / Flask-SQLAlchemy | Relational database storage and object-relational mapping |
| **AI / OCR Engine** | Groq API (`llama-3.2-90b-vision`) | Deep learning vision model for optical plate recognition |
| **Communication** | Mailjet REST API | Transactional email delivery for user verification and approvals |
| **Frontend Stack** | HTML5, Jinja2, Bootstrap 5 | Modern, responsive dashboard interface |
| **Security & Auth** | Flask-Login, Werkzeug, ItsDangerous | Session management, password hashing, and token signing |
| **Tunneling** | Serveo SSH | Port forwarding for public remote authorization links |

---

## 📁 Project Directory Structure

```
Final ANPR Project/
├── app/
│   ├── __init__.py               # Flask application factory & extension setup
│   ├── models.py                 # SQLAlchemy database models & relationships
│   ├── routes/                   # Application blueprints
│   │   ├── anpr.py               # Live camera feed & ANPR processing endpoints
│   │   ├── api.py                # Internal REST API routes
│   │   ├── auth.py               # Authentication, login, signup, verification
│   │   ├── dashboard.py          # Primary user & driver dashboard
│   │   ├── dashboard_admin.py    # Admin management panel
│   │   └── dashboard_partial.py  # AJAX partial rendering components
│   ├── static/                   # Static assets (CSS, JS, images, uploads)
│   ├── templates/                # Jinja2 templates (Auth, Dashboard, ANPR, Vehicles)
│   └── utils/                    # Core service integrations
│       ├── email_service.py      # Mailjet API wrapper & template renderer
│       └── ocr_groq.py           # Groq Vision API OCR parser
├── .env.example                  # Template for required environment variables
├── .gitignore                    # Excludes sensitive data, DB files, & pycache
├── check_groq_models.py          # Groq API vision model validator script
├── config.py                     # Flask environment configurations
├── init_db.py                    # Database schema creation script
├── init_parking_slots.py         # Slot pre-population seed script
├── project_comprehensive_summary.md # Comprehensive documentation source
├── requirements.txt              # Production dependency list
├── run.py                        # Application launcher entry point
└── transfer_instructions.md      # Deployment setup guide
```

---

## 🚀 Installation & Setup Guide

### 1. Prerequisites
- Python 3.9 or higher installed on your machine.
- Git installed on your system.
- API Keys for **Groq AI** and **Mailjet Email Service**.

### 2. Clone the Repository
```bash
git clone https://github.com/vedanshpandey166/ANPR-Project.git
cd ANPR-Project
```

### 3. Create & Activate Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables
Copy `.env.example` to create your local `.env` configuration file:
```bash
cp .env.example .env
```
Open `.env` and fill in your credential values:
```env
FLASK_APP=run.py
FLASK_ENV=development
SECRET_KEY=your_secure_random_secret_key

# Groq Vision AI Key (https://console.groq.com/)
GROQ_API_KEY=your_groq_api_key_here

# Mailjet Email Keys (https://www.mailjet.com/)
MAILJET_API_KEY=your_mailjet_api_key_here
MAILJET_API_SECRET=your_mailjet_api_secret_here
MAILJET_FROM_EMAIL=your_verified_email@example.com

# Public Base URL (Updated when using Serveo)
BASE_URL=http://127.0.0.1:5000
```

### 6. Initialize Database & Seed Parking Slots
```bash
python init_db.py
python init_parking_slots.py
```

### 7. Run Application
```bash
python run.py
```
Navigating to `http://127.0.0.1:5000` will open the ANPR Parking Control Dashboard.

---

## 🌐 Remote Access via Tunneling (Mobile Approvals)

To test vehicle entry approvals from external mobile networks, expose your local server using **Serveo**:

1. Open a new terminal window and execute:
   ```bash
   ssh -R 80:127.0.0.1:5000 serveo.net
   ```
2. Copy the generated HTTPS public URL (e.g., `https://random-subdomain.serveo.net`).
3. Set `BASE_URL` in your `.env` file to this URL:
   ```env
   BASE_URL=https://random-subdomain.serveo.net
   ```
4. Restart the Flask app (`python run.py`). Verification emails will now contain working public links for mobile devices!

---

## ⚙️ Environment Configuration Reference

| Key | Required | Description |
| :--- | :---: | :--- |
| `FLASK_APP` | Yes | Entry script (`run.py`) |
| `FLASK_ENV` | Yes | Environment mode (`development` / `production`) |
| `SECRET_KEY` | Yes | Flask session and CSRF signing secret |
| `GROQ_API_KEY` | Yes | Authentication key for Groq LLaMA 3.2 Vision OCR |
| `MAILJET_API_KEY` | Yes | Mailjet public API key for sending notifications |
| `MAILJET_API_SECRET` | Yes | Mailjet private API secret |
| `MAILJET_FROM_EMAIL` | Yes | Verified sender email address in Mailjet |
| `BASE_URL` | Yes | Application root URL (Localhost or Serveo public link) |

---

## 👤 Author & License

Developed by **Vedansh Pandey**
- GitHub: [@vedanshpandey166](https://github.com/vedanshpandey166)

Distributed under the **MIT License**. See `LICENSE` for details.
