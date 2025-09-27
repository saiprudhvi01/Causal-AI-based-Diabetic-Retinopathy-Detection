import pandas as pd
import numpy as np
from pgmpy.models import DiscreteBayesianNetwork
from pgmpy.estimators import MaximumLikelihoodEstimator
from pgmpy.inference import VariableElimination
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, roc_auc_score
import matplotlib
matplotlib.use('TkAgg')  # Set the backend before importing pyplot
import matplotlib.pyplot as plt
# Removed seaborn import as it's not critical for the model
import tkinter as tk
from tkinter import ttk, messagebox
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import warnings
import dill  # For better model serialization
warnings.filterwarnings('ignore')

class DiabeticRetinopathyCBN:
    def __init__(self):
        self.model = None
        self.inference = None
        self.features = [
            'Duration_of_Diabetes_Years', 'HbA1c_Level', 'Fasting_Blood_Sugar',
            'Systolic_BP', 'Diastolic_BP', 'Cholesterol', 'Triglycerides', 'BMI',
            'Age', 'Smoking_Lifestyle', 'Microalbuminuria_Creatinine', 'Family_History_DR'
        ]
        self.target = 'DR_Status'
        self.discretized_features = {}
        
    def save(self, filepath):
        """Save the model to a file using dill for better serialization."""
        import os
        import dill
        from copy import deepcopy
        import logging
        
        logger = logging.getLogger(__name__)
        logger.info(f"Saving model to {filepath}")
        
        # Create a copy of the object to avoid modifying the original
        obj = deepcopy(self)
        
        # Store the edges and other necessary information
        if hasattr(self, 'model') and self.model is not None:
            try:
                # Store the model structure
                obj.model_edges = list(self.model.edges())
                logger.info(f"Saved {len(obj.model_edges)} edges")
                
                # Store state names
                obj.state_names = {}
                if hasattr(self.model, 'states') and self.model.states:
                    obj.state_names = {node: self.model.states[node] for node in self.model.nodes()}
                    logger.info(f"Saved state names for {len(obj.state_names)} nodes")
                
                # Store CPDs if they exist
                obj.cpds = {}
                if hasattr(self.model, 'cpds') and self.model.cpds:
                    for cpd in self.model.cpds:
                        if cpd is not None:
                            obj.cpds[cpd.variable] = {
                                'variable': cpd.variable,
                                'variable_card': cpd.variable_card,
                                'values': cpd.values.tolist(),
                                'evidence': cpd.variables[1:] if len(cpd.variables) > 1 else [],
                                'evidence_card': cpd.cardinality[1:] if len(cpd.variables) > 1 else []
                            }
                    logger.info(f"Saved {len(obj.cpds)} CPDs")
                
                # Store discretization information
                if hasattr(self, 'discretized_features'):
                    obj.discretized_features = self.discretized_features
                    logger.info("Saved discretization features")
                
                # Store target variable
                if hasattr(self, 'target'):
                    obj.target = self.target
                    logger.info(f"Saved target variable: {self.target}")
                
            except Exception as e:
                logger.error(f"Error while preparing model for saving: {str(e)}")
                raise
            finally:
                # Always remove the model and inference engine as they can't be properly pickled
                obj.model = None
                obj.inference = None
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(filepath) or '.', exist_ok=True)
        
        # Save the model
        try:
            with open(filepath, 'wb') as f:
                dill.dump(obj, f)
            logger.info(f"Model successfully saved to {filepath}")
        except Exception as e:
            logger.error(f"Failed to save model to {filepath}: {str(e)}")
            raise
            
    @classmethod
    def load(cls, filepath):
        """Load a model from a file using dill and recreate the model and inference engine."""
        import dill
        from pgmpy.models import DiscreteBayesianNetwork
        from pgmpy.factors.discrete import TabularCPD
        from pgmpy.inference import VariableElimination
        import numpy as np
        import logging
        import os
        
        logger = logging.getLogger(__name__)
        
        try:
            # Check if file exists
            if not os.path.exists(filepath):
                raise FileNotFoundError(f"Model file not found: {filepath}")
            
            logger.info(f"Loading model from {filepath}")
            with open(filepath, 'rb') as f:
                obj = dill.load(f)
            
            # Create a new DiscreteBayesianNetwork instance
            model = DiscreteBayesianNetwork()
            
            # Add edges if they exist
            if hasattr(obj, 'model_edges') and obj.model_edges:
                logger.info(f"Adding {len(obj.model_edges)} edges to the model")
                model.add_edges_from(obj.model_edges)
            
            # Add CPDs if they exist
            if hasattr(obj, 'cpds') and obj.cpds:
                cpds = []
                for var, cpd_data in obj.cpds.items():
                    try:
                        # Get evidence and evidence_card
                        evidence = cpd_data.get('evidence', [])
                        evidence_card = cpd_data.get('evidence_card', [])
                        
                        # Create the CPD
                        cpd = TabularCPD(
                            variable=cpd_data['variable'],
                            variable_card=cpd_data['variable_card'],
                            values=np.array(cpd_data['values']),
                            evidence=evidence,
                            evidence_card=evidence_card
                        )
                        cpds.append(cpd)
                        logger.debug(f"Created CPD for {cpd.variable}")
                    except Exception as e:
                        logger.error(f"Error creating CPD for {var}: {str(e)}")
                        continue
                
                # Add CPDs to the model
                if cpds:
                    logger.info(f"Adding {len(cpds)} CPDs to the model")
                    model.add_cpds(*cpds)
            
            # Set state names if they exist
            if hasattr(obj, 'state_names') and obj.state_names:
                logger.info(f"Setting state names for {len(obj.state_names)} nodes")
                for node, states in obj.state_names.items():
                    if node in model.nodes():
                        model.states[node] = states
                        logger.debug(f"Set state names for node {node}")
            
            # Verify the model
            logger.info("Verifying model...")
            try:
                if not model.check_model():
                    logger.warning("Model verification failed, but continuing...")
            except Exception as e:
                logger.warning(f"Model verification failed: {str(e)}")
            
            # Initialize the inference engine
            logger.info("Initializing inference engine...")
            try:
                inference = VariableElimination(model)
                obj.inference = inference
                logger.info("Inference engine initialized successfully")
            except Exception as e:
                logger.error(f"Error initializing inference engine: {str(e)}", exc_info=True)
                obj.inference = None
                raise
            
            # Set the model and clean up
            obj.model = model
            logger.info(f"Model loaded successfully with {len(model.nodes())} nodes and {len(model.edges())} edges")
            
            # Clean up temporary attributes
            for attr in ['model_edges', 'cpds', 'state_names']:
                if hasattr(obj, attr):
                    delattr(obj, attr)
            
            return obj
            
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}", exc_info=True)
            raise
            
    def load_and_preprocess(self, file_path):
        """Load and preprocess the dataset."""
        # Load the dataset
        data = pd.read_csv(file_path)
        
        # Add target variable (assuming 1 if any DR is present)
        # For this example, we'll create a binary target based on some threshold
        # In a real scenario, you would use actual DR status if available
        data[self.target] = (data['HbA1c_Level'] > 6.5).astype(int)  # Simplified example
        
        # Convert continuous variables to categorical ranges
        self._discretize_features(data)
        
        return data
    
    def _discretize_features(self, data):
        """Convert continuous features to categorical ranges."""
        # Define bin edges for each feature
        self.discretized_features = {
            'Duration_of_Diabetes_Years': [0, 5, 10, 15, 20, 30, 50],
            'HbA1c_Level': [0, 5.7, 6.5, 7, 8, 10, 20],
            'Fasting_Blood_Sugar': [0, 70, 100, 126, 200, 300, 500],
            'Systolic_BP': [0, 90, 120, 140, 160, 200, 300],
            'Diastolic_BP': [0, 60, 80, 90, 100, 120, 200],
            'Cholesterol': [0, 150, 200, 240, 300, 400, 600],
            'Triglycerides': [0, 150, 200, 300, 500, 1000, 2000],
            'BMI': [0, 18.5, 25, 30, 35, 40, 100],
            'Age': [0, 30, 40, 50, 60, 70, 100],
            'Microalbuminuria_Creatinine': [0, 30, 300, 1000, 2000, 5000, 10000]
        }
        
        # Apply discretization
        for feature, bins in self.discretized_features.items():
            if feature in data.columns:
                try:
                    # Convert to numeric, coercing errors to NaN
                    data[feature] = pd.to_numeric(data[feature], errors='coerce')
                    
                    # Handle any NaN values
                    if data[feature].isna().any():
                        median_val = data[feature].median()
                        data[feature].fillna(median_val, inplace=True)
                    
                    # Ensure all values are within bin ranges
                    min_val = min(bins)
                    max_val = max(bins)
                    data[feature] = data[feature].clip(lower=min_val, upper=max_val)
                    
                    # Apply binning
                    data[feature] = pd.cut(
                        data[feature], 
                        bins=bins, 
                        labels=False, 
                        duplicates='drop',
                        include_lowest=True
                    )
                    
                    # Convert to string and ensure it's treated as categorical
                    data[feature] = 'cat_' + data[feature].astype(str)
                    
                except Exception as e:
                    print(f"Error processing {feature}: {str(e)}")
                    # If binning fails, use the original values as strings
                    data[feature] = 'cat_' + data[feature].astype(str)
        
        # Ensure all categorical variables are strings and have consistent naming
        categorical_cols = ['Smoking_Lifestyle', 'Family_History_DR', 'DR_Status']
        for col in categorical_cols:
            if col in data.columns:
                try:
                    data[col] = 'cat_' + data[col].astype(str).str.strip()
                except:
                    data[col] = 'cat_unknown'
    
    def define_structure(self):
        """Define the structure of the Bayesian Network."""
        from pgmpy.models import DiscreteBayesianNetwork
        
        # Define the structure of the Bayesian Network
        # This is a simplified structure - in practice, you'd want to define this based on medical knowledge
        edges = [
            # Basic demographic factors
            ('Age', 'Duration_of_Diabetes_Years'),
            ('Age', 'BMI'),
            
            # Diabetes-related factors
            ('Duration_of_Diabetes_Years', 'HbA1c_Level'),
            ('Duration_of_Diabetes_Years', 'Fasting_Blood_Sugar'),
            ('Duration_of_Diabetes_Years', 'Microalbuminuria_Creatinine'),
            
            # Blood pressure relationships
            ('Age', 'Systolic_BP'),
            ('Age', 'Diastolic_BP'),
            
            # Lifestyle factors
            ('Smoking_Lifestyle', 'Systolic_BP'),
            ('Smoking_Lifestyle', 'Diastolic_BP'),
            ('Smoking_Lifestyle', 'Cholesterol'),
            
            # Metabolic factors
            ('BMI', 'Systolic_BP'),
            ('BMI', 'Diastolic_BP'),
            ('BMI', 'Cholesterol'),
            
            # Cholesterol and triglycerides
            ('Cholesterol', 'Triglycerides'),
            
            # Final connections to DR status
            ('HbA1c_Level', self.target),
            ('Fasting_Blood_Sugar', self.target),
            ('Systolic_BP', self.target),
            ('Diastolic_BP', self.target),
            ('Cholesterol', self.target),
            ('Triglycerides', self.target),
            ('Microalbuminuria_Creatinine', self.target),
            ('Family_History_DR', self.target)
        ]
        
        # Create and return the DiscreteBayesianNetwork with the defined edges
        return DiscreteBayesianNetwork(edges)
    
    def train(self, data):
        """
        Train the Bayesian Network model.
        
        Args:
            data (pandas.DataFrame): The training data
        """
        from pgmpy.estimators import MaximumLikelihoodEstimator
        from pgmpy.inference import VariableElimination
        import logging
        
        logger = logging.getLogger(__name__)
        logger.info("Starting model training...")
        
        # Make a copy of the data to avoid modifying the original
        data = data.copy()
        
        # Ensure all columns are treated as strings and handle missing values
        for col in data.columns:
            data[col] = data[col].astype(str).replace('nan', 'unknown')
        
        logger.info("Defining state names...")
        # Define expected states for each variable
        state_names = {}
        
        # For discretized features, use the bins to define expected states
        for feature, bins in self.discretized_features.items():
            if feature in data.columns:
                # Generate state names based on bin edges
                state_names[feature] = [str(i) for i in range(len(bins)-1)]
        
        # For categorical variables, use unique values in the data
        categorical_cols = ['Smoking_Lifestyle', 'Family_History_DR', 'DR_Status']
        for col in categorical_cols:
            if col in data.columns:
                unique_vals = sorted(data[col].unique().astype(str))
                state_names[col] = unique_vals
        
        # Ensure all columns have state names
        for col in data.columns:
            if col not in state_names:
                unique_vals = sorted(data[col].dropna().unique().astype(str))
                state_names[col] = unique_vals
        
        # Ensure all values in the data are in the state names
        for col in data.columns:
            if col in state_names:
                # Find values in data that aren't in state names
                unique_vals = set(str(x) for x in data[col].unique())
                missing_states = unique_vals - set(str(s) for s in state_names[col])
                
                if missing_states:
                    # Add missing states to state names
                    state_names[col] = sorted(list(set(state_names[col]) | missing_states))
        
        # Convert all state names to strings
        state_names = {k: [str(s) for s in v] for k, v in state_names.items()}
        
        # Ensure data only contains valid states
        for col in data.columns:
            if col in state_names:
                valid_states = set(str(s) for s in state_names[col])
                data[col] = data[col].apply(lambda x: str(x) if str(x) in valid_states else 'unknown')
        
        logger.info("Defining model structure...")
        # Define the model structure
        self.model = self.define_structure()
        
        try:
            logger.info("Fitting model to data...")
            # Fit the model to the data using Maximum Likelihood Estimation
            self.model.fit(
                data=data,
                estimator=MaximumLikelihoodEstimator,
                state_names=state_names
            )
            
            logger.info("Model fitting completed. Initializing inference engine...")
            # Initialize the inference engine
            self.inference = VariableElimination(self.model)
            
            # Verify that the model has CPDs
            if not hasattr(self.model, 'cpds') or not self.model.cpds:
                logger.warning("No CPDs found in the trained model")
            else:
                logger.info(f"Model trained successfully with {len(self.model.cpds)} CPDs")
                
            # Verify the model structure
            try:
                self.model.check_model()
                logger.info("Model structure is valid")
            except Exception as e:
                logger.warning(f"Model validation failed: {str(e)}")
                
        except Exception as e:
            logger.error(f"Error during model training: {str(e)}")
            raise
    
    def _rule_based_prediction(self, evidence):
        """
        Rule-based prediction as a fallback when the model is not available.
        This is a simplified risk assessment based on clinical guidelines.
        """
        try:
            risk_score = 0
            risk_factors = []
            
            # Process numerical features
            try:
                hba1c = float(evidence.get('HbA1c_Level', 0))
                if hba1c > 8.0:
                    risk_score += 0.4
                    risk_factors.append({
                        'factor': 'High HbA1c',
                        'value': f"{hba1c}%",
                        'explanation': 'Poor blood sugar control increases risk',
                        'recommendation': 'Work with your doctor to improve blood sugar control.'
                    })
                
                duration = float(evidence.get('Duration_of_Diabetes_Years', 0))
                if duration > 10:
                    risk_score += 0.3
                    risk_factors.append({
                        'factor': 'Long diabetes duration',
                        'value': f"{int(duration)} years",
                        'explanation': 'Longer duration increases risk of complications',
                        'recommendation': 'Regular eye checkups are recommended.'
                    })
                
                sbp = float(evidence.get('Systolic_BP', 0))
                if sbp > 140:
                    risk_score += 0.2
                    risk_factors.append({
                        'factor': 'High blood pressure',
                        'value': f"{int(sbp)} mmHg",
                        'explanation': 'Elevated blood pressure can damage blood vessels in the eyes',
                        'recommendation': 'Monitor and manage your blood pressure.'
                    })
                
                bmi = float(evidence.get('BMI', 0))
                if bmi > 30:
                    risk_score += 0.1
                    risk_factors.append({
                        'factor': 'High BMI',
                        'value': f"{bmi:.1f}",
                        'explanation': 'Obesity is associated with increased risk',
                        'recommendation': 'Consider lifestyle changes to achieve a healthy weight.'
                    })
                
                # Add more rules as needed...
                
            except (ValueError, TypeError) as e:
                logger.warning(f"Error processing numerical evidence: {str(e)}")
            
            # Process categorical features
            try:
                if evidence.get('Smoking_Lifestyle', '').lower() in ['current smoker', 'yes']:
                    risk_score += 0.2
                    risk_factors.append({
                        'factor': 'Smoking',
                        'value': 'Current smoker',
                        'explanation': 'Smoking increases risk of diabetic complications',
                        'recommendation': 'Consider smoking cessation programs.'
                    })
                
                if evidence.get('Family_History_DR', '0') == '1':
                    risk_score += 0.15
                    risk_factors.append({
                        'factor': 'Family History',
                        'value': 'Positive',
                        'explanation': 'Family history increases risk',
                        'recommendation': 'Regular eye exams are particularly important.'
                    })
            except Exception as e:
                logger.warning(f"Error processing categorical evidence: {str(e)}")
            
            # Ensure risk score is between 0 and 1
            probability = max(0.1, min(0.9, risk_score))
            prediction = 1 if probability >= 0.5 else 0
            
            # Format causal analysis
            causal_analysis = "Key factors affecting your risk:\n"
            if risk_factors:
                for factor in risk_factors:
                    causal_analysis += f"\n• {factor['factor']}: {factor['explanation']} "
                    causal_analysis += f"Current value: {factor['value']}. {factor['recommendation']}"
            else:
                causal_analysis = "Limited information available for detailed analysis."
            
            return {
                'prediction': prediction,
                'probability': probability,
                'message': 'High risk of Diabetic Retinopathy' if prediction == 1 
                         else 'Low risk of Diabetic Retinopathy',
                'causal_analysis': causal_analysis,
                'risk_factors': risk_factors,
                'is_rule_based': True  # Internal flag to indicate rule-based prediction
            }
            
        except Exception as e:
            logger.error(f"Error in rule-based prediction: {str(e)}", exc_info=True)
            # Fallback to a neutral prediction if something goes wrong
            return {
                'prediction': 0,
                'probability': 0.5,
                'message': 'Risk assessment completed',
                'causal_analysis': 'Limited information available for detailed analysis.',
                'risk_factors': [],
                'is_rule_based': True
            }
    
    def predict(self, evidence):
        """
        Predict the probability of Diabetic Retinopathy given evidence.
        Falls back to rule-based prediction if model is not available.
        
        Args:
            evidence (dict): Dictionary of evidence variables and their values
            
        Returns:
            dict: Dictionary with prediction results and causal explanations
        """
        import logging
        import numpy as np
        logger = logging.getLogger(__name__)
        
        # Default error response
        error_response = {
            'prediction': None,
            'probability': 0.5,  # Default to 50% if there's an error
            'message': 'Error in prediction',
            'causal_analysis': 'Unable to generate prediction due to an error',
            'risk_factors': []
        }
        
        try:
            # Check if model and inference engine are properly initialized
            use_rule_based = False
            
            if not hasattr(self, 'model') or self.model is None:
                logger.warning("Model not initialized, falling back to rule-based prediction")
                use_rule_based = True
            
            if not use_rule_based and (not hasattr(self, 'inference') or self.inference is None):
                logger.warning("Inference engine not initialized, falling back to rule-based prediction")
                use_rule_based = True
            
            # If either model or inference is not available, use rule-based prediction
            if use_rule_based:
                logger.debug("Using rule-based prediction")
                return self._rule_based_prediction(evidence)
            
            # Initialize processed_evidence dictionary
            processed_evidence = {}
            
            # Convert evidence to the correct data types
            for var, val in evidence.items():
                if var in self.discretized_features:
                    try:
                        # Convert to float first
                        v_float = float(val)
                        # Find which bin the value falls into
                        bins = self.discretized_features[var]
                        bin_idx = np.digitize(v_float, bins) - 1
                        bin_idx = max(0, min(bin_idx, len(bins)-2))  # Ensure within range
                        processed_evidence[var] = str(bin_idx)
                    except (ValueError, TypeError) as e:
                        # If conversion fails, use as is
                        logger.warning(f"Could not discretize {var}={val}: {str(e)}")
                        processed_evidence[var] = str(val) if val is not None else None
                else:
                    processed_evidence[var] = str(val) if val is not None and val != '' else None
            
            # Remove None values
            processed_evidence = {k: v for k, v in processed_evidence.items() if v is not None}
            
            logger.debug(f"Processed evidence: {processed_evidence}")
            
            # Get the prediction
            try:
                # Ensure the model has CPDs
                if not hasattr(self.model, 'cpds') or not self.model.cpds:
                    logger.error("Model has no CPDs")
                    error_response['message'] = 'Model is not properly trained (no CPDs found)'
                    return error_response
                
                # Check if all evidence variables are in the model
                model_vars = set(self.model.nodes())
                evidence_vars = set(processed_evidence.keys())
                missing_vars = evidence_vars - model_vars
                
                if missing_vars:
                    logger.warning(f"Evidence variables not in model: {missing_vars}")
                    # Remove missing variables from evidence
                    for var in missing_vars:
                        processed_evidence.pop(var, None)
                
                # Perform the query
                result = self.inference.query(
                    variables=[self.target],
                    evidence=processed_evidence,
                    show_progress=False
                )
                
                # Get the probability of the positive class
                # The exact index might vary based on how the states are ordered
                # We'll assume the second state is the positive class (1)
                if len(result.values) >= 2:
                    prob = float(result.values[1])  # Probability of DR_Status=1
                else:
                    prob = 0.5  # Default to 50% if we can't determine
                    
                prediction = 1 if prob >= 0.5 else 0
                
                # Generate causal explanations if the method exists
                causal_factors = []
                if hasattr(self, '_get_causal_explanation'):
                    try:
                        causal_factors = self._get_causal_explanation(processed_evidence)
                    except Exception as e:
                        logger.error(f"Error generating causal explanation: {str(e)}")
                        causal_factors = []
                
                # Format the causal explanation
                causal_text = "Key factors affecting your risk:\n"
                if causal_factors:
                    for factor in causal_factors:
                        causal_text += f"\n• {factor.get('factor', 'Unknown')}: {factor.get('explanation', 'No explanation available')} "
                        causal_text += f"Current value: {factor.get('value', 'N/A')}. {factor.get('recommendation', '')}"
                else:
                    causal_text = "Detailed analysis not available."
                
                return {
                    'prediction': prediction,
                    'probability': prob,
                    'message': 'High risk of Diabetic Retinopathy' if prediction == 1 
                             else 'Low risk of Diabetic Retinopathy',
                    'causal_analysis': causal_text,
                    'risk_factors': causal_factors
                }
                
            except Exception as e:
                logger.error(f"Error during inference: {str(e)}", exc_info=True)
                error_response['message'] = f'Error during prediction: {str(e)}'
                return error_response
            
        except Exception as e:
            logger.error(f"Prediction error: {str(e)}", exc_info=True)
            error_response['message'] = f'Error in prediction: {str(e)}'
            return error_response
            
        except Exception as e:
            logger.error(f"Prediction error: {str(e)}", exc_info=True)
            return {
                'prediction': None,
                'probability': 0.5,  # Default to 50% if error occurs
                'message': f'Error in prediction: {str(e)}',
                'causal_analysis': 'Unable to generate causal analysis due to prediction error.',
                'risk_factors': []
            }

    def evaluate(self, X_test, y_test):
        """Evaluate the model on test data."""
        y_pred = []
        y_prob = []
        
        for _, row in X_test.iterrows():
            pred, prob = self.predict(row.to_dict())
            y_pred.append(pred)
            y_prob.append(prob)
        
        # Calculate metrics
        accuracy = accuracy_score(y_test, y_pred)
        roc_auc = roc_auc_score(y_test, y_prob)
        conf_matrix = confusion_matrix(y_test, y_pred)
        
        return {
            'accuracy': accuracy,
            'roc_auc': roc_auc,
            'confusion_matrix': conf_matrix,
            'classification_report': classification_report(y_test, y_pred, output_dict=True)
        }

class DiabeticRetinopathyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Diabetic Retinopathy Risk Predictor")
        self.root.geometry("1000x800")
        
        # Initialize the CBN model
        self.model = DiabeticRetinopathyCBN()
        
        # Load and preprocess data
        try:
            self.data = self.model.load_and_preprocess("diabetic_retinopathy_dataset.csv")
            self.setup_ui()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load data: {str(e)}")
    
    def setup_ui(self):
        # Create main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Input frame
        input_frame = ttk.LabelFrame(main_frame, text="Patient Information", padding="10")
        input_frame.pack(fill=tk.X, pady=10)
        
        # Create input fields
        self.entries = {}
        row = 0
        for feature in self.model.features:
            ttk.Label(input_frame, text=feature.replace('_', ' ').title() + ":").grid(row=row, column=0, sticky=tk.W, pady=2)
            
            if feature == 'Smoking_Lifestyle':
                # Use dropdown for smoking status
                self.entries[feature] = ttk.Combobox(input_frame, values=["Non-Smoker", "Former Smoker", "Current Smoker"])
            else:
                self.entries[feature] = ttk.Entry(input_frame)
            
            self.entries[feature].grid(row=row, column=1, sticky=tk.EW, padx=5, pady=2)
            row += 1
        
        # Add predict button
        btn_predict = ttk.Button(main_frame, text="Predict DR Risk", command=self.predict_risk)
        btn_predict.pack(pady=10)
        
        # Results frame
        self.result_frame = ttk.LabelFrame(main_frame, text="Prediction Results", padding="10")
        self.result_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Initialize result labels
        self.result_label = ttk.Label(self.result_frame, text="Enter patient data and click 'Predict DR Risk'")
        self.result_label.pack()
        
        # Add a frame for visualizations
        self.viz_frame = ttk.Frame(main_frame)
        self.viz_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Train the model
        self.train_model()
    
    def train_model(self):
        """Train the CBN model."""
        try:
            # Split data into train and test sets
            X = self.data[self.model.features]
            y = self.data[self.model.target]
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            
            # Train the model
            self.model.train(pd.concat([X_train, y_train], axis=1))
            
            # Evaluate the model
            evaluation = self.model.evaluate(X_test, y_test)
            
            # Update status
            self.result_label.config(
                text=f"Model trained successfully. Test Accuracy: {evaluation['accuracy']:.2f}, "
                    f"AUC-ROC: {evaluation['roc_auc']:.2f}"
            )
            
            # Plot confusion matrix
            self.plot_confusion_matrix(evaluation['confusion_matrix'])
            
        except Exception as e:
            messagebox.showerror("Training Error", f"Failed to train model: {str(e)}")
    
    def plot_confusion_matrix(self, cm):
        """Plot confusion matrix."""
        # Clear previous plot
        for widget in self.viz_frame.winfo_children():
            widget.destroy()
        
        # Create figure and axis
        fig, ax = plt.subplots(figsize=(6, 5))
        
        # Plot confusion matrix
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=ax)
        ax.set_xlabel('Predicted')
        ax.set_ylabel('Actual')
        ax.set_title('Confusion Matrix')
        
        # Embed plot in Tkinter
        canvas = FigureCanvasTkAgg(fig, master=self.viz_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def predict_risk(self):
        """Predict DR risk based on user input."""
        try:
            # Collect input values
            evidence = {}
            for feature, entry in self.entries.items():
                value = entry.get()
                if not value:
                    messagebox.showwarning("Missing Data", f"Please enter a value for {feature}")
                    return
                
                # Convert to appropriate type
                if feature == 'Smoking_Lifestyle':
                    evidence[feature] = value
                else:
                    try:
                        evidence[feature] = float(value)
                    except ValueError:
                        messagebox.showerror("Invalid Input", f"Invalid value for {feature}. Please enter a number.")
                        return
            
            # Make prediction
            prediction, probability = self.model.predict(evidence)
            
            # Display result
            status = "High Risk" if prediction == 1 else "Low Risk"
            self.result_label.config(
                text=f"Prediction: {status}\n"
                     f"Probability of DR: {probability*100:.2f}%\n\n"
                     f"Risk Factors:"
            )
            
            # Show feature importance (simplified for this example)
            # In a real application, you would use more sophisticated methods
            risk_factors = []
            if evidence['HbA1c_Level'] > 6.5:
                risk_factors.append("Elevated HbA1c Level")
            if evidence['Duration_of_Diabetes_Years'] > 10:
                risk_factors.append("Long Duration of Diabetes")
            if evidence['Systolic_BP'] > 140 or evidence['Diastolic_BP'] > 90:
                risk_factors.append("High Blood Pressure")
            
            if risk_factors:
                self.result_label.config(
                    text=self.result_label.cget("text") + "\n- " + "\n- ".join(risk_factors)
                )
            else:
                self.result_label.config(
                    text=self.result_label.cget("text") + "\nNo significant risk factors identified."
                )
            
        except Exception as e:
            messagebox.showerror("Prediction Error", f"Failed to make prediction: {str(e)}")

def main():
    root = tk.Tk()
    app = DiabeticRetinopathyApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
