# Django Job Portal

A web-based Job Portal application built using Django, Django REST Framework, MySQL, HTML, CSS, Bootstrap, and JavaScript.

The platform allows recruiters to manage job postings and candidates to search for jobs, view job details, and apply for available opportunities.

## Features

### Candidate
- User registration and login
- Browse available jobs
- Search and filter jobs
- View complete job details
- Apply for jobs with PDF resume upload
- Save jobs
- View candidate dashboard
- View interview details
- Receive notifications

### Recruiter
- Recruiter registration and login
- Post new job opportunities
- Manage job postings
- View recruiter dashboard
- Manage candidate applications
- Manage interview details

### General
- Django REST Framework APIs
- MySQL database integration
- User authentication
- Job search and filtering
- Pagination
- Responsive Bootstrap interface

## Technologies Used

- **Backend:** Python, Django, Django REST Framework
- **Frontend:** HTML, CSS, Bootstrap, JavaScript
- **Database:** MySQL
- **API Testing:** Postman
- **Version Control:** Git and GitHub

## Project Structure

```text
JobPortal/
│
├── JobPortal/
├── accounts/
├── interviews/
├── jobs/
├── notifications/
├── templates/
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/azadhussain92/jobportal.git
```

### 2. Navigate to the project folder

```bash
cd jobportal
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

Windows:

```bash
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure MySQL

- Install and start MySQL.
- Create a database named `jobportal_db`.
- Configure your database connection in `JobPortal/settings.py`.

### 7. Apply migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 8. Run the development server

```bash
python manage.py runserver
```

Open your browser:

```text
http://127.0.0.1:8000/
```

## Future Improvements

- Email notifications
- Advanced job recommendations
- Online deployment
- Enhanced recruiter and candidate features

## Author

**Azad Hussain**

GitHub: [azadhussain92](https://github.com/azadhussain92)
