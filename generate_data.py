import pandas as pd
import numpy as np
import os
import random
from datetime import datetime, timedelta

def generate_mock_data(num_records=500):
    np.random.seed(42)
    random.seed(42)
    
    genders = ['Male', 'Female']
    diseases = ['Diabetes', 'Hypertension', 'Asthma', 'Cardiovascular', 'Obesity']
    statuses = ['Active', 'Completed', 'Lost to Follow-up']
    
    data = []
    
    for i in range(1, num_records + 1):
        age = int(np.random.normal(loc=55, scale=15))
        age = max(18, min(age, 90))
        
        gender = random.choice(genders)
        disease = random.choice(diseases)
        
        # Diagnosis between 1 and 5 years ago
        days_ago = random.randint(365, 365*5)
        diagnosis_date = datetime.now() - timedelta(days=days_ago)
        
        # Follow-up date: past (missed/completed) or future (due)
        followup_days = random.randint(-180, 30)
        followup_date = datetime.now() + timedelta(days=followup_days)
        
        previous_followups = random.randint(0, 10)
        missed_count = random.randint(0, previous_followups) if previous_followups > 0 else 0
        followup_gap = random.randint(14, 180) # days between typical followups
        
        # Machine learning target: outcome (Missed Appointment Yes=1, No=0)
        # Probability depends on missed count and gap
        prob_miss = 0.1
        if missed_count > 2:
            prob_miss += 0.3
        if followup_gap > 90:
            prob_miss += 0.2
            
        outcome = 1 if random.random() < prob_miss else 0
        
        data.append({
            'Age': age,
            'Gender': gender,
            'Disease Type': disease,
            'Previous Follow-Ups': previous_followups,
            'Missed Count': missed_count,
            'Follow-Up Gap': followup_gap,
            'Outcome': outcome
        })
        
    df = pd.DataFrame(data)
    
    os.makedirs('datasets', exist_ok=True)
    df.to_csv('datasets/patient_data.csv', index=False)
    print("Generated datasets/patient_data.csv successfully.")

if __name__ == '__main__':
    generate_mock_data()
