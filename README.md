# Django Job Portal

A web-based Job Portal application developed using Python, Django, Django REST Framework (DRF), MySQL, HTML, CSS, Bootstrap, and JavaScript.

The platform connects job seekers with recruiters. Candidates can search and apply for jobs, while recruiters can post job opportunities, manage applications, and handle interview details.

## 🚀 Features

### 👨‍💻 Candidate Module
- Candidate registration and login
- Browse available jobs
- Search and filter jobs
- View complete job details
- Apply for jobs with PDF resume upload
- Save jobs for later
- Candidate dashboard
- View interview details
- Receive notifications

### 🏢 Recruiter Module
- Recruiter registration and login
- Post new job opportunities
- Manage job postings
- View recruiter dashboard
- View candidate applications
- Manage interview details
- Track application information

### ⚙️ General Features
- Django REST Framework APIs
- MySQL database integration
- User authentication
- Role-based access and permissions
- Job search and filtering
- API pagination
- Responsive Bootstrap interface
- Resume file upload
- Notification management

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Django | Web application framework |
| Django REST Framework | REST API development |
| MySQL | Database |
| HTML5 | Web page structure |
| CSS3 | Styling |
| Bootstrap 5 | Responsive UI |
| JavaScript | Frontend interactions |
| Postman | API testing |
| Git & GitHub | Version control |

## 📁 Project Structure

```text
JobPortal/
│
├── JobPortal/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── accounts/
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── permissions.py
│   ├── serializers.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── interviews/
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── serializers.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── jobs/
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── pagination.py
│   ├── permissions.py
│   ├── serializers.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── notifications/
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── serializers.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── templates/
│   ├── accounts/
│   │   ├── candidate_dashboard.html
│   │   ├── edit_job.html
│   │   ├── home.html
│   │   ├── login.html
│   │   ├── recruiter_dashboard.html
│   │   └── register.html
│   │
│   └── jobs/
│       ├── job_detail.html
│       └── job_list.html
│
├── .gitignore
├── README.md
├── manage.py
└── requirements.txt
```

## 🔄 Project Workflow

The following diagram explains how the Candidate, Recruiter, Django backend, and MySQL database interact.

```mermaid
flowchart TD
    A["User Opens Job Portal"] --> B["Home Page"]
    B --> C{"Select User Role"}

    C -->|Candidate| D["Candidate Registration / Login"]
    C -->|Recruiter| E["Recruiter Registration / Login"]

    D --> F["Candidate Dashboard"]
    E --> G["Recruiter Dashboard"]

    F --> H["Search Available Jobs"]
    H --> I["View Job Details"]
    I --> J["Apply for Job"]
    J --> K["Upload PDF Resume"]
    K --> L["Application Stored in MySQL"]

    G --> M["Post Job"]
    M --> N["Manage Job Postings"]
    N --> O["View Candidate Applications"]
    O --> P["Manage Interviews"]

    L --> O
    P --> Q["Interview Details"]
    Q --> R["Notifications"]

    subgraph Backend["Django + Django REST Framework"]
        S["API Views"]
        T["Serializers"]
        U["Models"]
        S --> T --> U
    end

    H -.-> S
    J -.-> S
    M -.-> S
    O -.-> S
    P -.-> S

    U <--> V[("MySQL Database")]
```

### Workflow Explanation

1. User opens the Job Portal home page.
2. Candidate or recruiter registers and logs in.
3. Candidates search for available jobs and view job descriptions.
4. Candidates apply by uploading their PDF resume.
5. Application information is stored in the database.
6. Recruiters post jobs and manage their job postings.
7. Recruiters view candidate applications and manage interviews.
8. Users receive notifications about relevant updates.

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/azadhussain92/jobportal.git
```

### 2. Navigate to the Project Folder

```bash
cd jobportal
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

For Windows:

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure MySQL Database

- Install and start MySQL.
- Create a database named `jobportal_db`.
- Configure your database credentials in `JobPortal/settings.py`.

### 7. Apply Database Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 8. Create Superuser

```bash
python manage.py createsuperuser
```

### 9. Run the Development Server

```bash
python manage.py runserver
```

Open your browser:

```text
http://127.0.0.1:8000/
```

## 🔮 Future Improvements

- Email notifications
- Advanced job recommendation system
- Online deployment
- Enhanced recruiter and candidate features

## 👨‍💻 Author

**Azad Hussain**

GitHub: [azadhussain92](https://github.com/azadhussain92)

---

⭐ If you find this project useful, consider giving it a star on GitHub.
