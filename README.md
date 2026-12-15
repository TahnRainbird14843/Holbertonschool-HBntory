[<img src="https://holbertonschool.com.au/wp-content/uploads/2023/02/Holberton-School.png">](https://holbertonschool.com.au/)

# HBntory

## Project Overview

HBntory is an inventory management system that allows administrators to manage users and branches, while branch users manage stock assigned to their branch. The system include a Backoffice applciation, a Client Web Interface, a database layer, and a WebSocket communication.

---

## Team Members

- Tahn R 
   - TahnRainbird14843
- Kevin H
   - iron-lotus1
- Carma H
   - 14835-create

---

## Architecture Summary

HBntory consists of:

- Cliet Web Interface
- Backoffice Application
- SQLite database
- Websocket Communication Layer

```text
Client Interface
        |
    WebSocket
        |
    Backoffice
        |
     Database
```

---

<details>
<summary>Setup Instructions</summary>

### Clone Repository

```bash
git clone https://github.com/TahnRainbird14843/Holbertonschool-HBntory.git
cd Holbertonschool-HBntory
git clone <https://github.com/TahnRainbird14843/Holbertonschool-HBntory.git>
git clone https://github.com/hbtn-edu/hbntory-products-api.git
cd hbntory-products-api
docker compose up --build -d
cd ../Holbertonschool-HBntory
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

</details>

Ensure to select at least one AI model when prompted

<details>
<summary>Running Each Service</summary>

### Configure AI

1. Run:
```bash
fcc-server
```
2. Create an API key at build.nvidia.com/settings/api-keys.
3. Open the Admin UI URL from the server log.
4. Open NVIDIA NIM in Providers, click Add Key, paste the key, and click Save. Leave MODEL on default
5. Click Apply to save your selection


### Run Application

```bash
python run_app.py
```

### Run Backoffice

```bash
cd backoffice
python web_api.py
```

</details>

---

<details>
<summary>Database Initialization</summary>

### Create Database

```bash
sqlite3 database/inventory.db
python database/create_tables.py
python database/initialize_database.py
```

### Verify Tables

```bash
sqlite3 database/inventory.db

.tables
```

Expected tables:

- users
- branches
- stock

</details>

---

<details>
<summary>Accessing Backoffice</summary>

1. Start application.
```bash
python run_app.py
```

2. Open in browser:
```text
http://127.0.0.1:5000
```

3. Click Login.

4. Login using an administrator account.

Current administrator features:
- View Users
- Add Users
- Assign Branches
- Soft Delete Users
- Restore Users
- View Branches
- Add Branches
- Delete Branches
- View Branch Details
- Logout

</details>

<details>
<summary>Accessing Common User</summary>

1. Start application.
```bash
python run_app.py
```

2. Open in browser:
```text
http://127.0.0.1:5000
```

3. Click Login.

4. Login using an Common-user account.

Current common-user features:
- View stock from external API list
- Add stock from external API list
- Remove stock from external API list
- Each user has there own branch that they are assigned to Canberra/Melbourne
- Logout

</details>
---

<details>
<summary>Using Client Web Interface</summary>

1. Open main page.
2. Navigate to the "Chat with us" page
3. Request product details for a list of products/keywords seperated by commas.

</details>

---

## Main Technical Decisions

- Flask used for Backoffice services.
- SQLite used for database storage.
- SQLAlchemt used as ORM.
- JWT authentication used for session management.
- Soft delete implemented for user accounts.
- WebSockets selected for client communication
- Branch-based access control for user permissions.

---

## Known Limitations

- 

## Optional Features Implemented

- JWT authentication
- User soft delete and restore
- Branch assignment through drop down menu
- Branch management interface
- Branchd tail view
- Admin dashboard
- logout functionality

## Project Structure

<details>
<summary>📁 backoffice</summary>

```text
backoffice/
├── web_api.py
├── common_user_routes.py
└── admin_routes.py
```

Contains:
- Authentication routes
- Admin dashboard
- User management
- Branch management

</details>

<details>
<summary>📁 database</summary>

```text
database/
├── database.py
├── init_db.py
├── models/
└── services/
```

Contains:
- Database connection setup
- SQLAlchemy models
- Business logic services

</details>

<details>
<summary>📁 database/models</summary>

```text
models/
├── user.py
├── branch.py
└── stock.py
```

Contains:
- User model
- Branch model
- Stock model

</details>

<details>
<summary>📁 database/services</summary>

```text
services/
├── user_service.py
├── branch_service.py
└── stock_service.py
```

Contains:
- User operations
- Branch operations
- Stock operations

</details>

<details>
<summary>📁 templates</summary>

```text
templates/
├── main.html
├── login.html
├── admin.html
├── users.html
├── user_dashboard.py
├── update_stock.py
├── branches.html
├── branch_stock.py
└── branch_details.html
```

Contains:
- Frontend templates
- Admin dashboard pages
- User management pages
- Branch management pages

</details>
