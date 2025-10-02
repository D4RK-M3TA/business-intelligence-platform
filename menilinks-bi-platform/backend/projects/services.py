import joblib
import os
import numpy as np
from django.conf import settings

class ProjectPredictionService:
    def __init__(self):
        # Load models and encoders
        ml_dir = os.path.join(settings.BASE_DIR, '..', 'ML')
        self.duration_model = joblib.load(os.path.join(ml_dir, 'duration_model.joblib'))
        self.cost_model = joblib.load(os.path.join(ml_dir, 'cost_model.joblib'))
        self.label_encoders = joblib.load(os.path.join(ml_dir, 'label_encoders.joblib'))

    def predict_project(self, project_data):
        """
        Predict duration and cost for a project based on its characteristics
        """
        try:
            # Prepare features for prediction
            features = {
                'complexity': project_data['complexity'],
                'team_size': project_data['team_size'],
                'department': project_data['department']
            }

            # Encode categorical features
            encoded_features = {}
            for feature, value in features.items():
                if feature in self.label_encoders:
                    encoded_features[feature] = self.label_encoders[feature].transform([value])[0]
                else:
                    encoded_features[feature] = value

            # Create feature array
            feature_array = np.array([
                encoded_features['complexity'],
                encoded_features['team_size'],
                encoded_features['department']
            ]).reshape(1, -1)

            # Make predictions
            duration_prediction = self.duration_model.predict(feature_array)[0]
            cost_prediction = self.cost_model.predict(feature_array)[0]

            return {
                'predicted_duration': float(duration_prediction),
                'predicted_cost': float(cost_prediction)
            }
        except Exception as e:
            print(f"Error in prediction: {str(e)}")
            return None 