"""Model-related classes and functions for the Diabetic Retinopathy Risk Predictor."""

class DummyModel:
    """Dummy model for testing the application without a real ML model."""
    
    def predict(self, evidence):
        """Make a prediction based on the provided evidence.
        Make a prediction based on the provided evidence.
        
        Args:
            evidence (dict): Dictionary containing patient data
            
        Returns:
            dict: Prediction results including risk factors and recommendations
        """
        return {
            'prediction': 1 if evidence.get('HbA1c_Level', 0) > 7 else 0,
            'probability': min(evidence.get('HbA1c_Level', 0)/10, 1),
            'risk_factors': [
                {
                    'factor': 'High HbA1c Level', 
                    'value': evidence.get('HbA1c_Level', 0), 
                    'explanation': 'High blood sugar levels can damage blood vessels in the retina', 
                    'recommendation': 'Consult with your doctor to better manage your blood sugar levels'
                },
                {
                    'factor': 'Blood Pressure', 
                    'value': evidence.get('Systolic_BP', 0), 
                    'explanation': 'High blood pressure can worsen diabetic retinopathy', 
                    'recommendation': 'Monitor and manage your blood pressure regularly'
                },
                {
                    'factor': 'Cholesterol', 
                    'value': evidence.get('Cholesterol', 0), 
                    'explanation': 'High cholesterol can contribute to blood vessel damage', 
                    'recommendation': 'Maintain a healthy diet and exercise regularly'
                }
            ]
        }
