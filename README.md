# Expense Tracker Web App

This is a simple expense tracker web application built using Flask.  
I made this project to practice backend development with Python and to build a small, practical web app for tracking daily income and expenses.

The project focuses on clarity, usability, and learning how a full web application works from scratch.

---

## Features

- Add income and expense transactions
- View expenses day-wise
- Monthly summary view
- Category selection with a custom “Other” option
- Detailed reason/description for each transaction
- Edit and delete transactions
- Clean and modern UI using HTML and CSS
- Data stored locally using SQLite

---

## Tech Stack

- Python  
- Flask  
- SQLite  
- HTML  
- CSS  

---

## How Data is Stored

- All data is stored locally in an SQLite database
- Each transaction contains:
  - Date
  - Type (income or expense)
  - Category
  - Amount
  - Description
- Data persists as long as the database file exists

This project does not include authentication or user accounts.

---

## Running the Project Locally

1. Clone the repository
   ```git clone https://github.com/your-username/expense-tracker.git ```
2. Navigate to the project folder and go to CMD
   ```cd expense-tracker ```
3. Run the application
   ``` app.py ```
4. Open the app in your browser with the URL provided
   for example
   ``` http://127.0.0.1:5000```
