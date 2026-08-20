import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
import pickle
import os

class PredictionManager:
    def __init__(self, data_path='datasets/patient_data.csv', model_path='models/rf_model.pkl'):
        self.data_path = data_path
        self.model_path = model_path
        self.model = None
        self.accuracy = 0
        self.cm = None
        self.report = None
        
        if os.path.exists(self.model_path):
            with open(self.model_path, 'rb') as f:
                self.model = pickle.load(f)

    def train_model(self):
        if not os.path.exists(self.data_path):
            print("Dataset not found!")
            return False
            
        df = pd.read_csv(self.data_path)
        
        df_encoded = pd.get_dummies(df, columns=['Gender', 'Disease Type'], drop_first=True)
        
        X = df_encoded.drop('Outcome', axis=1)
        y = df_encoded['Outcome']
        
        self.columns = X.columns
        os.makedirs('models', exist_ok=True)
        with open('models/model_columns.pkl', 'wb') as f:
            pickle.dump(self.columns, f)

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.model.fit(X_train, y_train)
        
        y_pred = self.model.predict(X_test)
        self.accuracy = accuracy_score(y_test, y_pred)
        self.cm = confusion_matrix(y_test, y_pred)
        self.report = classification_report(y_test, y_pred, output_dict=True)
        
        with open(self.model_path, 'wb') as f:
            pickle.dump(self.model, f)
            
        return True

    def predict_risk(self, patient_data):
        """
        patient_data: dict with Age, Gender, Disease Type, Previous Follow-Ups, Missed Count, Follow-Up Gap
        """
        if self.model is None:
            if not self.train_model():
                return None, 0.0
                
        with open('models/model_columns.pkl', 'rb') as f:
            model_columns = pickle.load(f)
            
        df = pd.DataFrame([patient_data])
        df_encoded = pd.get_dummies(df, columns=['Gender', 'Disease Type'])
        
        df_encoded = df_encoded.reindex(columns=model_columns, fill_value=0)
        
        prediction = self.model.predict(df_encoded)[0]
        probabilities = self.model.predict_proba(df_encoded)[0]
        risk_percentage = probabilities[1] * 100
        
        return prediction, risk_percentage

if __name__ == '__main__':
    manager = PredictionManager()
    manager.train_model()
    print(f"Model trained with accuracy: {manager.accuracy*100:.2f}%")
