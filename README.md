# 🔎 CampusFind – Multi-College Lost and Found Platform

### A Web-Based Lost and Found Management System for College Students

CampusFind is a web-based Lost and Found platform developed using Python Flask. It helps students from multiple colleges report lost or found items, search for belongings, and submit claims through a centralized platform.

The system provides a simple way to connect students who have lost their belongings with those who have found them.

## 🚀 Project Overview

In colleges, students frequently lose personal belongings such as ID cards, books, wallets, mobile phones, and other items.

Traditional lost-and-found processes can make it difficult to identify and recover these items.

CampusFind provides a centralized digital platform where students can report items, browse listings, and manage claims.

## ✨ Key Features

- **User Registration and Login:** Students can create accounts and securely log in.
- **Report Lost Items:** Users can report belongings they have lost.
- **Report Found Items:** Users can list items they have found.
- **Search and Filter:** Search and filter reported items to find relevant listings.
- **Claim Management:** Students can submit claims for found items.
- **Accept or Reject Claims:** Item owners can review and respond to claims.
- **Status Tracking:** Track item and claim statuses.
- **Login Protection:** Redirects unauthenticated users to the login page when accessing protected features.
- **Multi-College Support:** Designed to support students across multiple colleges.

## 🛠️ Technologies Used

| Category | Technology |
|---|---|
| Backend | Python |
| Web Framework | Flask |
| Database ORM | Flask-SQLAlchemy |
| Database | SQLite |
| Frontend | HTML |
| Styling | CSS |
| Database Toolkit | SQLAlchemy |
| Template Engine | Jinja2 |
| Authentication Utilities | Werkzeug |

## ⚙️ Application Workflow

1. A student registers and logs into the platform.
2. The student reports a lost or found item.
3. Other students browse, search, and filter available listings.
4. A student submits a claim for a relevant found item.
5. The item owner reviews the claim.
6. The owner accepts or rejects the claim.
7. The platform updates the claim and item status accordingly.

## 📁 Project Structure

```text
CampusFind/
│
├── static/
│   └── style.css
│
├── templates/
│   ├── HTML template files
│
├── app.py
├── requirements.txt
└── README.md
```

*Note: The structure above is a simplified overview. Refer to the repository for the complete project files.*

## 💻 Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/CampusFind-Lost-and-Found-Platform.git
```

### 2. Navigate to the Project Directory

```bash
cd CampusFind-Lost-and-Found-Platform
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

Windows PowerShell:

```bash
venv\Scripts\Activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

## 🎯 Project Objectives

- Digitize the college lost-and-found process.
- Provide a centralized platform for item reporting.
- Make searching and identifying belongings easier.
- Enable structured claim submission and approval.
- Demonstrate practical Python backend and database development.

## 🔮 Future Enhancements

- Image uploads for lost and found items.
- Email notifications for claim updates.
- College-wise filtering and dashboards.
- Admin dashboard for platform management.
- Improved security and deployment to a cloud platform.

## 👨‍💻 Author

**CampusFind – Multi-College Lost and Found Platform**

Developed as a Python Flask Web Development portfolio project.

---
