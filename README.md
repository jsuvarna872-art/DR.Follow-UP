# Doctor Follow-Up Management System

A full-stack hospital management web application designed to help doctors manage patient records, predict missed follow-up appointments using Machine Learning, and perform data analytics.

## Features

* **User Authentication:** Secure doctor registration and login using Flask-Login and password hashing.
* **Patient Management:** Full CRUD (Create, Read, Update, Delete) capabilities for patient records.
* **Dashboard & Reminders:** Automated reminders for upcoming and missed follow-up dates.
* **Data Analytics:** Visualizations of patient demographics and disease distributions using Pandas, Matplotlib, and Seaborn.
* **Machine Learning Predictions:** A Scikit-Learn Random Forest model that predicts the likelihood of a patient missing their next appointment based on age, gap, and history.
* **CSV Export:** Downloadable reports for all patients, due patients, or missed follow-ups.

## Technologies Used

* **Backend:** Python 3, Flask, SQLAlchemy, SQLite
* **Data Science:** Pandas, NumPy, Scikit-Learn, Matplotlib, Seaborn
* **Frontend:** HTML5, CSS3, JavaScript, Bootstrap 5, FontAwesome, Chart.js

## Project Structure

* `app.py`: Main Flask application with all routes.
* `models.py`: SQLAlchemy database models (Doctor, Patient).
* `analytics.py`: Data processing and matplotlib chart generation.
* `ml_model.py`: Random Forest machine learning pipeline.
* `generate_data.py`: Script to generate mock patient data.
* `templates/`: HTML Jinja2 templates.
* `static/`: CSS styling, JS scripts, and generated plot images.

## Setup Instructions

1. Ensure you have Python installed.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Generate the mock dataset:
   ```bash
   python generate_data.py
   ```
4. Train the initial Machine Learning model:
   ```bash
   python ml_model.py
   ```
5. Run the Flask application:
   ```bash
   python app.py
   ```
6. Open your browser and go to `http://127.0.0.1:5000/`. Register a new account to get started!
