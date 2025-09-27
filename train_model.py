import os
import sys
import logging
import pandas as pd
import dill
from cbn_diabetic_retinopathy import DiabeticRetinopathyCBN
from pgmpy.estimators import MaximumLikelihoodEstimator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

def train_and_save_model():
    try:
        logger.info("Starting model training...")
        
        # Initialize and train model
        logger.info("Initializing model...")
        model = DiabeticRetinopathyCBN()
        
        # Load and preprocess data
        logger.info("Loading and preprocessing data...")
        data_file = 'diabetic_retinopathy_dataset.csv'
        if not os.path.exists(data_file):
            raise FileNotFoundError(f"Data file '{data_file}' not found!")
            
        data = model.load_and_preprocess(data_file)
        logger.info(f"Loaded {len(data)} records with {len(data.columns)} features")
        
        # Ensure all required columns are present
        required_columns = ['Duration_of_Diabetes_Years', 'HbA1c_Level', 'Fasting_Blood_Sugar',
                           'Systolic_BP', 'Diastolic_BP', 'Cholesterol', 'Triglycerides', 'BMI',
                           'Age', 'Smoking_Lifestyle', 'Microalbuminuria_Creatinine', 'Family_History_DR',
                           'DR_Status']
        
        missing_cols = [col for col in required_columns if col not in data.columns]
        if missing_cols:
            raise ValueError(f"Missing required columns in the dataset: {', '.join(missing_cols)}")
        
        # Train the model
        logger.info("Training model...")
        model.train(data)
        logger.info("Model training completed successfully")
        
        # Verify the model has CPDs before saving
        if not hasattr(model, 'model') or not hasattr(model.model, 'cpds') or not model.model.cpds:
            raise ValueError("Model training failed - no CPDs were generated")
            
        logger.info(f"Model has {len(model.model.cpds)} CPDs")
        
        # Save the model
        os.makedirs('models', exist_ok=True)
        model_path = os.path.join('models', 'diabetic_retinopathy_model.pkl')
        
        # Save the model structure and parameters
        model_to_save = DiabeticRetinopathyCBN()
        model_to_save.model = model.model
        model_to_save.discretized_features = model.discretized_features
        model_to_save.target = model.target
        
        # Ensure we have the model edges for reconstruction
        if hasattr(model, 'model') and hasattr(model.model, 'edges'):
            model_to_save.model_edges = list(model.model.edges())
        
        # Save the model
        model_to_save.save(model_path)
        logger.info(f"Model saved to {model_path}")
        
        return True
        
    except Exception as e:
        logger.error(f"Error during model training: {str(e)}", exc_info=True)
        return False

if __name__ == "__main__":
    success = train_and_save_model()
    if success:
        logger.info("Training completed successfully!")
        sys.exit(0)
    else:
        logger.error("Training failed!")
        sys.exit(1)
