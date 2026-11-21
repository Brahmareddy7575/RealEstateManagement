# Real Estate Management System

A web-based **Real Estate Management System** built using Django to manage property records, portfolio information, rehabilitation projects, and property-related data across multiple sheets.

The application centralizes property information and organizes it into different management sections, making it easier to track properties, maintain records, and manage real estate operations.

---

## Overview

The Real Estate Management System is designed to manage real estate properties through a centralized database and a web-based interface.

The system includes a primary **Portfolio** table and additional property management sheets, allowing property information to be organized according to its stage and management requirements.

### Main Objectives

- Centralize real estate property information.
- Maintain structured property records.
- Manage properties across different sheets.
- Reduce duplicate data entry.
- Maintain consistent data across related sections.
- Support database integration with existing property data.
- Provide a simple interface for managing property information.

---

## Features

### 1. Portfolio Management

The Portfolio table acts as the primary property database.

It stores the main property information used throughout the application.

Key functionalities include:

- Centralized property records.
- Property identification using Property ID.
- Property information management.
- Sale-related information.
- Sale price and sale date tracking.
- Base data management for related property sheets.

### 2. Ready to Rehab

This section manages properties that are ready for rehabilitation.

It allows the application to organize properties that are in the ready-to-rehab stage and maintain their related information, including status tracking.

### 3. Rehab Management

The Rehab sheet is used to manage properties currently associated with rehabilitation activities.

It supports organizing rehab-related property records and tracking their status.

### 4. Status Management

Status fields are used to identify and track property conditions or workflow stages in the relevant sections.

Status information helps organize and monitor property records.

### 5. Centralized Database

The application uses a database to store property information.

The database structure is designed to support:

- Property records.
- Property identification.
- Related management sheets.
- Sale information.
- Status tracking.
- Data persistence.

### 6. Web-Based Interface

The system provides a Django-powered web interface for accessing and managing property information.

The interface includes navigation between different property management sections.

---

## Application Structure

The application is organized around the following major sections:

| Section | Purpose |
|---|---|
| Portfolio | Main property records and centralized property information |
| Ready to Rehab | Properties identified as ready for rehabilitation |
| Rehab | Properties undergoing or associated with rehabilitation management |
| Status | Tracks property conditions and management stages |
| Sale Information | Stores sale price and sale date information |

---

## Data Management

### Portfolio as the Base Table

The Portfolio table serves as the primary data source for the application.

The intended workflow is:

1. Property information is maintained in the Portfolio.
2. The property is identified using its Property ID.
3. Related sheets organize property information according to their respective management stages.
4. Status information is maintained where applicable.
5. Sale information is recorded when required.

### Data Flow

```text
                  ┌─────────────────────┐
                  │      Portfolio      │
                  │   Main Property DB  │
                  └──────────┬──────────┘
                             │
              ┌──────────────┼──────────────┐
              │              │              │
              ▼              ▼              ▼
     ┌────────────────┐ ┌──────────────┐ ┌──────────────┐
     │ Ready to Rehab│ │    Rehab     │ │ Sale Details │
     │    Records    │ │   Records    │ │              │
     └────────────────┘ └──────────────┘ └──────────────┘
```

> The actual synchronization and relationship behavior depends on the application's implemented database models and sheet configuration.

---

## Database Structure

The database contains property-related information organized through Django models.

The system's database structure supports the management of:

- Property identification.
- Portfolio information.
- Ready-to-Rehab records.
- Rehab records.
- Property status.
- Sale price.
- Sale date.
- Related property information.

### Property Identification

The **Property ID** is used as the primary identifier for property records.

This helps identify individual properties and maintain consistency across the application.

### Database Design Principles

- Use a centralized property data structure.
- Avoid unnecessary duplicate property records.
- Maintain the existing column structure where required.
- Allow nullable fields where the data is optional.
- Maintain property relationships using database references where applicable.
- Preserve existing database data during integration and schema changes.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| Django | Web framework |
| HTML | Page structure |
| CSS | User interface styling |
| JavaScript | Frontend interactions, where implemented |
| MySQL | Database support |
| SQLite | Local development database option, if configured |
| Git | Version control |
| GitHub | Source code repository and collaboration |

---

## Project Structure

A typical Django project structure:

```text
RealEstateManagement/
│
├── manage.py
├── requirements.txt
├── db.sqlite3
│
├── realestate_django/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
│
├── application/
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   ├── urls.py
│   ├── sheet_config.py
│   ├── templates/
│   └── migrations/
│
└── README.md
```

> The exact directory and application names may vary depending on the current project configuration.

---

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Brahmareddy7575/RealEstateManagement.git
```

Navigate into the project:

```bash
cd RealEstateManagement
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

**Windows:**

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

If the project does not have a requirements file yet, install Django and the required database packages based on the project configuration.

### 5. Configure the database

Update the database settings in your Django configuration or environment variables.

Configure the following values as applicable:

```text
DB_ENGINE
DB_NAME
DB_USER
DB_PASSWORD
DB_HOST
DB_PORT
```

Do not commit database passwords, secret keys, or other credentials to GitHub.

### 6. Apply database migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 7. Run the development server

```bash
python manage.py runserver
```

Open the application in your browser:

```text
http://127.0.0.1:8000/
```

---

## Database Integration

The project can be configured to connect to an existing database containing property data.

Before connecting to an existing database:

1. Verify the database name.
2. Verify the database username.
3. Verify database credentials.
4. Verify the database host and port.
5. Confirm that the database contains the expected tables.
6. Ensure Django models match the existing database schema.
7. Back up the database before applying schema changes.
8. Verify that existing property data remains intact.

### Important

When connecting to an existing database, migrations should be reviewed carefully. Do not reset, delete, or recreate existing tables without verifying the impact on stored property data.

---

## Development Workflow

The project uses Git for version control.

### Branching Workflow

```text
main
  │
  └── table-update
```

Development changes are implemented in a separate branch before merging into the main branch.

### Push Changes

```bash
git add .
git commit -m "Update project changes"
git push origin table-update
```

### Merge Changes into Main

1. Push the working branch to GitHub.
2. Create a Pull Request.
3. Set the base branch to `main`.
4. Set the compare branch to `table-update`.
5. Review the changes.
6. Merge the Pull Request.

After merging:

```bash
git checkout main
git pull origin main
```

---

## Backup and Data Safety

Database backups are recommended before making major changes.

Important practices:

- Back up the existing database before migrations.
- Preserve existing property records.
- Review changes to database models before applying migrations.
- Do not remove database records unintentionally.
- Keep database credentials out of version control.
- Verify the database after schema changes.

---

## Future Improvements

Possible future enhancements include:

- Advanced property search and filtering.
- Property status dashboards.
- Improved property reporting.
- Financial summaries.
- Rehab cost tracking.
- Property history tracking.
- User authentication and permissions.
- Exporting property reports.
- Automated database backup functionality.
- Improved mobile-responsive interface.

---

## Repository

**GitHub Repository:**

https://github.com/Brahmareddy7575/RealEstateManagement

---

## Author

Real Estate Management System Development Team

---

## License

License information can be added according to the project's distribution and usage requirements.
"# realestate_django" 
