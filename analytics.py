import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import os
from models import db, Patient



class AnalyticsManager:
    def __init__(self, data_path='datasets/patient_data.csv', app=None):
        self.data_path = data_path
        self.static_img_dir = 'static/images'
        os.makedirs(self.static_img_dir, exist_ok=True)
        self.app = app
        
        sns.set_theme(style="whitegrid", palette="muted")

    def get_db_data(self):
        if self.app:
            with self.app.app_context():
                patients = Patient.query.all()
                data = [{
                    'Age': p.age,
                    'Gender': p.gender,
                    'Disease': p.disease,
                    'Status': p.status,
                    'Diagnosis Date': p.diagnosis_date,
                    'Follow-Up Date': p.followup_date
                } for p in patients]
                return pd.DataFrame(data)
        return pd.DataFrame()

    def generate_disease_distribution(self, df):
        if df.empty: return None
        plt.figure(figsize=(8, 6))
        disease_col = 'Disease Type' if 'Disease Type' in df.columns else 'Disease'
        df[disease_col].value_counts().plot.pie(autopct='%1.1f%%', startangle=90, cmap='Set2')
        plt.title('Disease Distribution')
        plt.ylabel('')
        path = os.path.join(self.static_img_dir, 'disease_dist.png')
        plt.savefig(path, bbox_inches='tight')
        plt.close()
        return 'images/disease_dist.png'

    def generate_age_distribution(self, df):
        if df.empty: return None
        plt.figure(figsize=(8, 6))
        sns.histplot(df['Age'], bins=20, kde=True, color='#0d6efd')
        plt.title('Age Distribution')
        plt.xlabel('Age')
        plt.ylabel('Count')
        path = os.path.join(self.static_img_dir, 'age_dist.png')
        plt.savefig(path, bbox_inches='tight')
        plt.close()
        return 'images/age_dist.png'

    def calculate_metrics(self, df):
        if df.empty:
            return {'total': 0, 'avg_age': 0, 'std_age': 0, 'most_common_disease': 'N/A'}
            
        metrics = {
            'total': len(df),
            'avg_age': np.mean(df['Age']),
            'std_age': np.std(df['Age']),
        }
        
        disease_col = 'Disease Type' if 'Disease Type' in df.columns else 'Disease'
        if disease_col in df.columns:
            metrics['most_common_disease'] = df[disease_col].mode()[0]
        else:
            metrics['most_common_disease'] = 'N/A'
            
        return metrics

    def update_all_analytics(self):
        if os.path.exists(self.data_path):
            df = pd.read_csv(self.data_path)
        else:
            df = self.get_db_data()
            
        if df.empty:
            return None
            
        self.generate_disease_distribution(df)
        self.generate_age_distribution(df)
        
        return self.calculate_metrics(df)
