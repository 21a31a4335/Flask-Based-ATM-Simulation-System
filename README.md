# Flask-Based ATM Simulation System

## Project Overview

This project is a web-based ATM Simulation System developed using Flask and MySQL.

The application simulates core ATM functionalities such as:

- User Authentication
- Balance Checking
- Cash Deposit
- Cash Withdrawal
- PIN Update
- Transaction History
- Bank Statement Generation

The project uses Flask session management for secure login handling and MySQL database integration for storing account and transaction details.

---

## Technologies Used

- Python
- Flask
- HTML
- CSS
- MySQL
- Jinja Templates

---

## Features

- Account Number & PIN Login
- Session Handling
- Balance Inquiry
- Deposit Money
- Withdraw Money
- Change PIN
- Transaction Tracking
- Bank Statement View
- Database Connectivity using MySQL

---

## Project Structure

```bash
project/
│
├── templates/
├── static/
├── atm.py
├── requirements.txt
├── README.md
└── .gitignore
```

---

## Database

Database Name:

```sql
atm
```

Main Tables:

- user_data
- transactions

---

## Installation

### Step 1: Clone Repository

```bash
git clone <repository-link>
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Configure MySQL Database

Create a MySQL database named:

```sql
CREATE DATABASE atm;
```

Create required tables inside the database.

---

## Run the Project

```bash
python atm.py
```

Application runs on:

```bash
http://127.0.0.1:5003
```

---

## Future Improvements

- Password Encryption
- OTP Verification
- Admin Dashboard
- PDF Statement Download
- Responsive UI Design
- Online Fund Transfer

---

## Author

Sowmya Sree Velpula