## PennyPlan – Full-Stack Expense & Budget Tracker
PennyPlan is a full-stack web application designed to help users track daily expenses, set category-wise monthly budgets, and analyze spending patterns through interactive visualizations.

## 🚀 Key Features

1. 🔐 User Authentication
-Secure login and signup system
-Passwords stored using hashing for security

2. 💸 Expense Management
-Add expenses with category, amount, description, and date
-View all expenses in a structured table
-Category tagging for better analysis

3. 📅 Budget Management
-Set category-wise monthly budgets
-Budget inputs increment logically (₹100 steps)
-Overspending alerts displayed on the dashboard

4. 📊 Analytics & Insights
-Monthly expense trend (Line Chart)
-Category-wise spending distribution (Pie Chart)
-Month-based filtering without page reload

## 🛠 Tech Stack
- Frontend: HTML, CSS, JavaScript
- Backend: Flask (Python)
- Database: MySQL
- Charts: Chart.js


## 🧠 How the Application Works

User signs up / logs in
User adds expenses through a form
Data is stored permanently in MySQL
Budgets are set per category
Dashboard:
Fetches real data from the database
Displays alerts if budgets are exceeded
Visualizes data using Chart.js
Users can filter analytics by month dynamically


## ⚙️ Setup Instructions
1. Clone the repository  
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
3. Configure MySQL Database
   Create the database and tables:
        CREATE DATABASE pennyplan;
        USE pennyplan;

        CREATE TABLE users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100),
            email VARCHAR(100) UNIQUE,
            password VARCHAR(255),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE expenses (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT,
            category VARCHAR(50),
            amount DECIMAL(10,2),
            description VARCHAR(255),
            expense_date DATE
        );

        CREATE TABLE budgets (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT,
            category VARCHAR(50),
            monthly_limit DECIMAL(10,2)
        );
4. Run the Application
   python app.py


