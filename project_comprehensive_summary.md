# Project Summary: Intelligent ANPR Parking Management System

## 1. Project Overview
The **Intelligent ANPR Parking Management System** is a secure, automated solution designed to modernize vehicle entry and exit procedures. By leveraging **Automatic Number Plate Recognition (ANPR)** and **AI-driven validation**, the system replaces manual guarding with a seamless, digital workflow. It ensures that only authorized vehicles can enter premises while providing real-time tracking, billing, and strict security controls.

### Key Objectives
- **Automation**: Minimize human intervention in vehicle access control.
- **Security**: Enforce strict identity verification and prevent unauthorized entry.
- **Transparency**: Maintain a complete audit trail of all actions and financial transactions.
- **User Experience**: Provide owners with self-service tools for vehicle management and entry approval.

---

## 2. System Architecture

The application is built on a robust **Model-View-Controller (MVC)** architecture using the **Flask** micro-framework. It integrates local processing with cloud-based AI and communication services.

### Technology Stack
- **Backend**: Python (Flask)
- **Database**: SQLite (Managed via SQLAlchemy ORM)
- **Frontend**: HTML5, Jinja2 Templating, Bootstrap 5 (Responsive UI)
- **AI/ML Engine**: Groq API (LLaMA 3.2 90b Vision) for optical character recognition.
- **Communication**: Mailjet API for transactional emails and notifications.
- **Security**: Werkzeug (Hashing), Flask-Login (Session Management), ItsDangerous (Secure Tokens).

### Architecture Diagram
```mermaid
graph TD
    User[User / Vehicle Owner] -- Public URL --> Internet
    Admin[Administrator] -- Public URL --> Internet
    Internet -- Tunneled Request --> Serveo[Serveo Tunnel Endpoint]
    Serveo -- Forwarding --> Local[Localhost:5000]
    
    subgraph "Local Execution Environment"
        Local --> App[Flask Application]
        App --> DB[(SQLite Database)]
        App -- Rendering --> Templates[Jinja2 / HTML]
    end
    
    subgraph "Cloud Integration"
        App -- Image Data --> Groq[Groq AI Vision API]
        App -- SMTP/API --> Mailjet[Mailjet Email Service]
    end
    
    Groq -- Plate Text --> App
    Mailjet -.-> User
```

---

## 3. Network & Remote Interaction
To facilitate **real-time interaction**—specifically allowing vehicle owners to approve entry requests from their mobile devices while the system runs on a local machine—we utilize **SSH Tunneling**.

### Tunneling Configuration
We expose the local Flask server (running on port 5000) to the public internet using **Serveo**. This creates a publicly accessible URL that can be embedded in email notifications.

**Command:**
```bash
ssh -R 80:localhost:5000 serveo.net
```
*Note: The actual command used in development allows for a random subdomain or a custom one if configured.*

**Purpose:**
1.  **Remote Access**: Allows the Mailjet service and external users (on their phones) to reach the `localhost` server.
2.  **link Resolution**: Ensures that "Verify Email" and "Allow Entry" links in emails work correctly outside the local network.

---

## 4. Workflows

### Workflow 1: User Onboarding
1.  **Sign Up**: User registers with Name, Email, Phone.
2.  **Verification**: System sends a secure link via Mailjet.
3.  **Access**: User clicks link (routed via Serveo) -> Email Verified -> Dashboard Access Granted.

### Workflow 2: Live Entry Process (The Secure Loop)
This is the core operational feature where physical entry meets digital authorization.

```mermaid
sequenceDiagram
    participant Cam as Camera / Upload
    participant Sys as ANPR System
    participant DB as SQLite DB
    participant API as Groq AI
    participant Owner as Vehicle Owner (Remote)
    
    Cam->>Sys: Capture Vehicle Image
    Sys->>API: Send Image (Vision Model)
    API-->>Sys: Return Plate Number (e.g., MH12AB1234)
    Sys->>DB: Query Vehicle Status
    
    alt Vehicle Verified & Owner Valid
        Sys->>Owner: Send "Entry Request" Email
        Note right of Sys: "Action Required: Allow Entry?"
        Owner->>Sys: Click "YES - Allow Entry" (via Public URL)
        Sys->>DB: Validate Token & Check Slot Availability
        Sys->>DB: Create Parking Session & Alloc Slot
        Sys-->>Cam: DISPLAY: "ACCESS GRANTED"
    else Vehicle Unknown / Not Verified
        Sys-->>Cam: DISPLAY: "REDIRECT TO REGISTRATION"
    end
```

### Workflow 3: Exit & Billing
1.  **Selection**: Operator selects the vehicle from the "Active Sessions" list.
2.  **Calculation**: System calculates duration: `Duration = Current Time - Entry Time`.
3.  **Pricing**: Applies billing logic (e.g., First 30 mins free, then ₹20/hr).
4.  **Closure**: 
    -   Slot marked `AVAILABLE`.
    -   Session marked `COMPLETED`.
    -   Bill generated and saved to history.

---

## 5. Core Modules & Features

### A. Identity & Access Management (IAM)
-   **Role-Based Access Control (RBAC)**: Distinct privileges for **Admins** and **Users**.
-   **Global Verification**: Unverified users are strictly restricted.

### B. Vehicle & Owner Management
-   **Owner-Centric Identity**: System displays "Owner Name" for all vehicles, ensuring accountability.
-   **Privacy**: Sensitive ID proofs are masked.

### C. Live ANPR
-   **Duplicate Prevention**: Logic prevents "Double Entry" for vehicles already parked.
-   **AI Recognition**: Uses State-of-the-Art LLaMA Vision model.

### D. Administrative Control
-   **Audit Trails**: Every action (Login, Entry, Block) is logged with `Actor Type` (SYSTEM/ADMIN/USER).
-   **History**: Complete logs of all past sessions and financial records.

---

## 6. Database Schema (ER Model)

```mermaid
erDiagram
    USER ||--o{ VEHICLE : owns
    USER ||--o{ AUDIT_LOG : triggers
    VEHICLE ||--o{ APPROVAL : requires
    VEHICLE ||--o{ PARKING_SESSION : has
    PARKING_SLOT ||--o{ PARKING_SESSION : hosts
    PARKING_SESSION ||--|| PARKING_BILL : generates

    USER {
        int id
        string email
        string role
        boolean is_verified
    }
    VEHICLE {
        int id
        string number_plate
        string driver_name "Owner Name"
        string driver_email "Owner Email"
    }
    PARKING_SESSION {
        int id
        datetime entry_time
        datetime exit_time
        string status
    }
    PARKING_BILL {
        float amount
        string status
    }
```

---

## 7. Research Significance
This system demonstrates the practical integration of **Generative AI (Vision)** into legacy facility management workflows. It successfully replaces hardware-dependent access (RFIDs) with a **software-defined security layer** that uses:
1.  **Biometrics of the Car** (Number Plate)
2.  **Digital Identity of the Owner** (Email Verification)
3.  **Real-Time Edge-to-Cloud Connectivity** (Tunneling)

This triad creates a cost-effective, highly secure, and auditable parking solution.
