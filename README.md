
# Mini Banking System (FastAPI)

## Overview

A simple fullstack **banking simulation app** built with FastAPI (backend) and Jinja2 templates (frontend).
This project demonstrates authentication, multiple accounts, and transaction management — all integrated in a lightweight but realistic banking software.




## Features

- **User Authentication** 
    - Register new users
    - Login/Logout with session cookies
- **Dashboard** 
    - Personalized welcome page after login
    - Quick actions for accounts and logout
- **Multiple Accounts Support** 
    - Each user can create and manage multiple accounts (current and savings)
    - Accounts store balance information
- **Transactions** 
    - Deposit funds
    - Withdraw funds (Prevent negative balance)
    - Transfer funds between accounts (you can tranfer to someone else's account but cannot Transfer money from other's account)

- **UI with Jinja Templates** 
    - Responsive pages with Bootstrap
    - Clean layouts for landing page, dashboard, and accounts




## Tech Stack

- **Backend** - FastAPI (python)
- **Frontend** - Jinja2 templates and Bootstrap
- **Database** - SQLite (via SQLAlchemy ORM)
- **Auth** - Session cookies
- **Server** - Uvicorn
## Installation and Running

Clone the project

```bash
  git clone https://github.com/harsh1sinha/mini_bank.git

```

Create a virtual environment:

```bash
  python -m venv venv
  source venv/bin/activate   # On Linux/Mac
  venv\Scripts\activate      # On Windows
```

Install dependencies

```bash
  pip install -r requirements.txt
```

Start the server

```bash
  uvicorn app.main:app --reload

```

