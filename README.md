\# Lucknow Public Library Management System



A multi-branch Library Management System built with \*\*Python, Django, and MySQL\*\*. The application is designed to manage library operations across multiple branches, including book inventory, members, memberships, circulation, reservations, fines, and reports.



\## Project Overview



The system supports a fictional Lucknow Public Library Network with three branches:



\- Hazratganj

\- Gomti Nagar

\- Aliganj



It provides a centralized platform for managing library resources and monitoring branch-level operations.



\## Features



\### 1. Branch Management

\- Manage multiple library branches.

\- Maintain branch information and active status.

\- Associate inventory and members with branches.



\### 2. Book Management

\- Manage books, authors, and categories.

\- Track individual physical book copies.

\- Store ISBN, publisher, edition, publication year, and language.

\- Track book-copy availability and status.



\### 3. Member Management

\- Register and manage library members.

\- Maintain member profiles and membership status.

\- Associate members with their registration branches.



\### 4. Membership Management

\- Student, Regular, and Premium membership plans.

\- Configurable fees, durations, borrowing limits, and loan periods.

\- Membership renewal history.

\- Membership validity and status tracking.



\### 5. Circulation Management

\- Track book loans and returns.

\- Monitor due dates and overdue loans.

\- Manage book reservations and pickup status.

\- Track loan renewals and lost books.



\### 6. Fine Management

\- Configure daily fine amounts and grace periods.

\- Assess and track fines.

\- Record fine payments.

\- Support cash, UPI, card, and bank transfer payment methods.



\### 7. Dashboard and Reports

\- Dashboard statistics.

\- Inventory reports.

\- Circulation reports.

\- Fine reports.

\- Branch-level operational summaries.



\### 8. Testing

\- Automated Django test suite.

\- Service-level tests for business logic.

\- Management command for sample membership data.



\## Technology Stack



| Technology | Purpose |

|---|---|

| Python | Backend programming |

| Django 5.2 | Web framework |

| MySQL 8 | Relational database |

| HTML | Page structure |

| Bootstrap 5 | Responsive UI |

| Django ORM | Database operations |

| django-environ | Environment configuration |

| Git and GitHub | Version control |



\## Project Structure



```text

lucknow\_library\_management/

│

├── apps/

│   ├── books/

│   ├── branches/

│   ├── circulation/

│   ├── dashboard/

│   ├── members/

│   └── reports/

│

├── config/

│   ├── settings.py

│   ├── urls.py

│   └── wsgi.py

│

├── domain/

│   └── fine\_strategies/

│

├── templates/

│   ├── books/

│   ├── dashboard/

│   ├── members/

│   └── reports/

│

├── manage.py

├── requirements.txt

├── .env.example

├── .gitignore

└── README.md

```



\## Installation and Setup



\### 1. Clone the repository



```bash

git clone https://github.com/YOUR\_USERNAME/lucknow-library-management.git

cd lucknow-library-management

```



\### 2. Create a virtual environment



Windows PowerShell:



```powershell

python -m venv .venv

.\\.venv\\Scripts\\Activate.ps1

```



\### 3. Install dependencies



```bash

python -m pip install -r requirements.txt

```



\### 4. Configure MySQL



Create a MySQL database:



```sql

CREATE DATABASE lucknow\_library\_db;

```



Create a dedicated MySQL user and grant it access to the database, or use an existing database account with appropriate permissions.



\### 5. Configure environment variables



Copy `.env.example` to `.env` and update the values for your local environment.



Example:



```env

SECRET\_KEY=your-secret-key

DEBUG=True

ALLOWED\_HOSTS=127.0.0.1,localhost



DB\_NAME=lucknow\_library\_db

DB\_USER=your\_mysql\_username

DB\_PASSWORD=your\_mysql\_password

DB\_HOST=127.0.0.1

DB\_PORT=3306

```



\*\*Never commit your actual `.env` file or database password to GitHub.\*\*



\### 6. Apply migrations



```bash

python manage.py migrate

```



\### 7. Create an administrator account



```bash

python manage.py createsuperuser

```



\### 8. Add sample membership data



After creating the three required branch records, run:



```bash

python manage.py seed\_members

```



The command creates three membership plans and six sample members with memberships. It can be run repeatedly without duplicating those sample records.



\### 9. Start the development server



```bash

python manage.py runserver

```



Open:



```text

http://127.0.0.1:8000/

```



Django administration:



```text

http://127.0.0.1:8000/admin/

```



\## Running Tests



Run the complete automated test suite:



```bash

python manage.py test

```



Run Django system checks:



```bash

python manage.py check

```



Check for missing migrations:



```bash

python manage.py makemigrations --check --dry-run

```



\## Architecture



The application uses a modular Django architecture with separate applications for books, branches, members, circulation, dashboard, and reports.



Business logic is organized into service modules, while reusable membership policy creation is handled through a factory. Fine calculation strategies are separated into the domain layer.



See \[docs/architecture.md](docs/architecture.md) for the database relationship diagram.



\## Database



The application uses MySQL with Django ORM models, foreign-key relationships, indexes, validation, and database constraints.



\## Future Enhancements



\- Role-based staff permissions.

\- Dedicated circulation interface.

\- Automated email and SMS notifications.

\- PDF and Excel report exports.

\- Online member portal.

\- Deployment to a production hosting platform.



\## Author



\*\*Omrita Kumari\*\*



B.Tech Computer Science and Engineering



GitHub: \[omritakumari](https://github.com/omritakumari)



LinkedIn: \[Omrita Kumari](https://linkedin.com/in/omrita-kumari-733228380)



\## License



This project is currently intended for educational and portfolio purposes.



