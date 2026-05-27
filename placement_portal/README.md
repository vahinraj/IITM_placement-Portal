# Placement Portal Application

A role-based web application built using Flask that enables institutes to manage campus placement activities efficiently.

This project was developed as part of the IIT Madras BS Degree Program requirements.

---

## Tech Stack

- Backend: Flask  
- Frontend: Jinja2, HTML, Bootstrap 5  
- Database: SQLite  
- ORM: Flask-SQLAlchemy  
- Authentication: Flask-Login  

---

## Project Overview

The Placement Portal Application allows three types of users to interact with the system:

1. Admin (Institute Placement Cell)  
2. Company  
3. Student  

The system manages:

- Company registrations and approvals  
- Placement drive creation and approval  
- Student applications  
- Application status tracking  
- Resume uploads  
- Placement statistics  

---

## User Roles and Functionalities

### Admin

- Pre-existing superuser  
- Approves or rejects company registrations  
- Approves or rejects placement drives  
- Views all students, companies, and drives  
- Blacklists students or companies  
- Dashboard with placement statistics  

---

### Company

- Registers and waits for admin approval  
- Creates placement drives  
- Views student applications  
- Shortlists or rejects candidates  
- Tracks drive status  

---

### Student

- Self-registers  
- Uploads resume  
- Views approved placement drives  
- Applies to drives  
- Tracks application status  
- Views placement history  

---

## Database Design

The application uses SQLite and creates all tables programmatically.

### Tables

**User**
- id  
- name  
- email  
- password  
- role  
- approved  
- blacklisted  

**Student**
- id  
- user_id (Foreign Key)  
- department  
- cgpa  
- resume  

**Company**
- id  
- user_id (Foreign Key)  
- company_name  
- hr_contact  
- website  

**Drive**
- id  
- company_id  
- job_title  
- job_description  
- eligibility  
- deadline  
- status  

**Application**
- id  
- student_id  
- drive_id  
- status  

---

## Setup Instructions

### 1. Download the Project

Place the folder on your local machine.

---

### 2. Create Virtual Environment

```bash
python -m venv venv