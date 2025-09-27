import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

# ---------- ToolTip Class ----------
class ToolTip:
    def __init__(self, widget, text=''):
        self.widget = widget
        self.text = text
        self.tooltip = None
        self.widget.bind('<Enter>', self.enter)
        self.widget.bind('<Leave>', self.leave)

    def enter(self, event=None):
        x, y, _, _ = self.widget.bbox("insert")
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 25
        self.tooltip = tk.Toplevel(self.widget)
        self.tooltip.wm_overrideredirect(True)
        self.tooltip.wm_geometry(f"+{x}+{y}")
        label = ttk.Label(
            self.tooltip, text=self.text, background="#ffffe0",
            relief='solid', borderwidth=1, padding=5
        )
        label.pack()

    def leave(self, event=None):
        if self.tooltip:
            self.tooltip.destroy()
            self.tooltip = None

# ---------- Main Application ----------
import os
import sys
import dill
import logging
import traceback

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,  # Changed to DEBUG for more detailed logs
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('app.log')
    ]
)
logger = logging.getLogger(__name__)

# Set up exception handling
def handle_exception(exc_type, exc_value, exc_traceback):
    """Handle uncaught exceptions"""
    logger.error("Uncaught exception", exc_info=(exc_type, exc_value, exc_traceback))
    error_msg = f"An unexpected error occurred: {str(exc_value)}\n\n{traceback.format_exc()}"
    messagebox.showerror("Unexpected Error", error_msg)

sys.excepthook = handle_exception

def load_model():
    """Load the trained model"""
    model_path = os.path.join('models', 'diabetic_retinopathy_model.pkl')
    if not os.path.exists(model_path):
        error_msg = f"Model not found at {model_path}. Please train the model first."
        logger.error(error_msg)
        messagebox.showerror("Error", error_msg)
        return None
    
    try:
        logger.info(f"Loading model from {model_path}")
        with open(model_path, 'rb') as f:
            model = dill.load(f)
        logger.info("Model loaded successfully")
        return model
    except Exception as e:
        error_msg = f"Failed to load model: {str(e)}"
        logger.error(error_msg, exc_info=True)
        messagebox.showerror("Error", error_msg)
        return None

class DRApp:
    def __init__(self, root, model):
        self.root = root
        self.model = model
        self.root.title("Diabetic Retinopathy Risk Predictor")
        self.root.configure(bg="#f0f0f0")
        self.root.state('zoomed')  # Start maximized
        self.smoking_status = tk.StringVar(value="Non-smoker")
        self.family_history = tk.BooleanVar(value=False)
        self.input_vars = {}
        self.create_style()
        self.create_header()
        self.create_input_section()
        self.create_result_section()
        self.create_footer()

    def create_style(self):
        self.style = ttk.Style()
        self.style.configure('TLabel', background="#f0f0f0", font=('Arial', 10))
        self.style.configure('Header.TLabel', font=('Arial', 16, 'bold'))
        self.style.configure('Accent.TButton', font=('Arial', 10, 'bold'),
                             background="#4CAF50", foreground='white')
        self.style.configure('TFrame', background="#f0f0f0")
        
    
    def load_model(self):
        """Load the trained model from file using the custom load method."""
        model_dir = 'models'
        model_path = os.path.join(model_dir, 'diabetic_retinopathy_model.pkl')
        
        # Create models directory if it doesn't exist
        if not os.path.exists(model_dir):
            try:
                os.makedirs(model_dir)
                messagebox.showinfo("Info", f"Created directory: {os.path.abspath(model_dir)}")
                raise FileNotFoundError("Model not found. Please train the model first by running train_model.py")
            except Exception as e:
                raise Exception(f"Failed to create models directory: {str(e)}")
        
        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"Model file not found at {os.path.abspath(model_path)}\n"
                "Please train the model first by running train_model.py"
            )
        
        try:
            # Import the model class
            from cbn_diabetic_retinopathy import DiabeticRetinopathyCBN
            
            # Load the model using the class method
            self.model = DiabeticRetinopathyCBN.load(model_path)
            
            if not hasattr(self.model, 'predict') or not callable(getattr(self.model, 'predict')):
                raise AttributeError("The loaded model doesn't have a predict method")
                
        except Exception as e:
            error_msg = str(e)
            if "No module named 'seaborn'" in error_msg:
                error_msg += "\n\nSeaborn is not installed but is required for visualization. "
                error_msg += "Please install it using: pip install seaborn"
            raise Exception(f"Error loading model: {error_msg}")
    
    def create_header(self):
        header = ttk.Label(self.root, text="Diabetic Retinopathy Risk Assessment Tool", style='Header.TLabel')
        header.pack(pady=15)

    def create_input_section(self):
        """Create the input form section."""
        input_frame = ttk.LabelFrame(
            self.root,
            text="Patient Information",
            padding=(15, 10)
        )
        input_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Create input fields
        fields = [
            ("Duration of Diabetes (years)", "Duration_of_Diabetes_Years"),
            ("HbA1c Level (%)", "HbA1c_Level"),
            ("Fasting Blood Sugar (mg/dL)", "Fasting_Blood_Sugar"),
            ("Systolic BP (mmHg)", "Systolic_BP"),
            ("Diastolic BP (mmHg)", "Diastolic_BP"),
            ("Cholesterol (mg/dL)", "Cholesterol"),
            ("Triglycerides (mg/dL)", "Triglycerides"),
            ("BMI", "BMI"),
            ("Age", "Age"),
            ("Microalbuminuria (mg/g)", "Microalbuminuria_Creatinine")
        ]
        
        # Create a frame for the input grid
        grid_frame = ttk.Frame(input_frame)
        grid_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Create input fields in a grid
        self.input_vars = {}
        for i, (label_text, field_name) in enumerate(fields):
            # Create label
            label = ttk.Label(grid_frame, text=label_text)
            label.grid(row=i, column=0, sticky=tk.W, pady=2, padx=5)
            
            # Create entry
            var = tk.StringVar()
            entry = ttk.Entry(grid_frame, textvariable=var, width=15)
            entry.grid(row=i, column=1, sticky=tk.W, pady=2, padx=5)
            
            # Store the variable
            self.input_vars[field_name] = var
            
            # Add tooltip if ToolTip class is defined
            if 'ToolTip' in globals():
                ToolTip(entry, text=f"Enter {label_text.lower()}")
        
        # Add smoking status
        smoking_frame = ttk.LabelFrame(input_frame, text="Smoking Status", padding=10)
        smoking_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Radiobutton(smoking_frame, text="Non-smoker", variable=self.smoking_status, value="Non-smoker").pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(smoking_frame, text="Former Smoker", variable=self.smoking_status, value="Former Smoker").pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(smoking_frame, text="Current Smoker", variable=self.smoking_status, value="Current Smoker").pack(side=tk.LEFT, padx=10)
        
        # Add family history
        family_frame = ttk.Frame(input_frame)
        family_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Checkbutton(
            family_frame,
            text="Family History of Diabetic Retinopathy",
            variable=self.family_history
        ).pack(side=tk.LEFT)
        
        # Add predict button
        button_frame = ttk.Frame(input_frame)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        predict_btn = ttk.Button(
            button_frame,
            text="Assess Risk",
            command=self.predict_risk,
            style='Accent.TButton',
            width=20
        )
        predict_btn.pack(pady=10)
        
        # Add tooltip for the button if ToolTip is defined
        if 'ToolTip' in globals():
            ToolTip(predict_btn, text="Click to assess the risk of diabetic retinopathy")
    
    def create_result_section(self):
        """Create the result display section."""
        # Result frame
        self.result_frame = ttk.LabelFrame(
            self.root,
            text="Risk Assessment Results",
            padding=(15, 10)
        )
        self.result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Initialize result labels
        self.result_text = tk.StringVar()
        self.result_text.set("Please enter patient data and click 'Assess Risk'")
        
        self.result_label = ttk.Label(
            self.result_frame,
            textvariable=self.result_text,
            wraplength=800,
            justify=tk.LEFT,
            font=('Arial', 11)
        )
        self.result_label.pack(anchor='w', pady=10, padx=10)
        
        # Risk factors frame
        self.risk_factors_frame = ttk.LabelFrame(
            self.result_frame,
            text="Key Risk Factors",
            padding=(15, 10)
        )
        self.risk_factors_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.risk_factors_text = tk.StringVar()
        self.risk_factors_label = ttk.Label(
            self.risk_factors_frame,
            textvariable=self.risk_factors_text,
            wraplength=800,
            justify=tk.LEFT,
            foreground='#d9534f',
            font=('Arial', 10)
        )
        self.risk_factors_label.pack(anchor='w', pady=5, padx=5)
        
        # Add visualization frame
        self.risk_canvas_frame = ttk.LabelFrame(
            self.result_frame,
            text="Risk Visualization",
            padding=(15, 10)
        )
        self.risk_canvas_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
    def create_footer(self):
        footer = ttk.Label(
            self.root,
            text="This tool provides a risk assessment and should not be used as a substitute for professional medical advice.",
            wraplength=800,
            foreground='#666666',
            font=('Arial', 9)
        )
        footer.pack(side=tk.BOTTOM, pady=10)
    
    def update_visuals(self, result):
        # Update text
        risk_level = "High Risk" if result['prediction'] == 1 else "Low Risk"
        prob = result.get('probability', 0) * 100
        self.result_text.set(f"Risk Level: {risk_level} | Probability: {prob:.1f}%")

        # Clear previous canvas
        for widget in self.risk_canvas_frame.winfo_children():
            widget.destroy()

        # Dynamic pie + bar charts with responsive sizing
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        fig.patch.set_facecolor('#f0f0f0')
        fig.set_tight_layout(True)

        # Pie chart
        ax1.pie([result['probability'], 1 - result['probability']],
                labels=[f'{risk_level}\n{prob:.1f}%', ''],
                colors=['#d9534f' if result['prediction'] else '#5cb85c', '#f0f0f0'],
                startangle=90, wedgeprops={'edgecolor': 'white'})
        ax1.set_title('Risk Level')

        # Top risk factors bar chart
        factors = result.get('risk_factors', [])
        if factors:
            names = [f['factor'] for f in factors[:5]]
            scores = [0.8 if 'High' in f['factor'] else 0.5 for f in factors[:5]]
            colors = ['#d9534f' if s >= 0.7 else '#f0ad4e' for s in scores]
            ax2.barh(names, scores, color=colors)
            ax2.set_xlim(0, 1)
            ax2.set_title("Key Risk Factors")

        canvas = FigureCanvasTkAgg(fig, master=self.risk_canvas_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        NavigationToolbar2Tk(canvas, self.risk_canvas_frame).pack()
        
    def predict_risk(self):
        try:
            evidence = {k: float(v.get() or 0) for k, v in self.input_vars.items()}
            evidence['Smoking_Lifestyle'] = self.smoking_status.get()
            evidence['Family_History_DR'] = '1' if self.family_history.get() else '0'
            
            # Call model prediction
            result = self.model.predict(evidence)
            self.update_visuals(result)
            
        except Exception as e:
            logger.error(f"Prediction error: {str(e)}", exc_info=True)
            messagebox.showerror("Error", f"Prediction failed: {str(e)}")

    def show_detailed_analysis(self, result):
        """Display detailed analysis of the prediction results."""
        try:
            analysis_window = tk.Toplevel(self.root)
            analysis_window.title("Detailed Risk Analysis")
            analysis_window.geometry("800x600")
            
            # Add a title
            title_label = ttk.Label(
                analysis_window, 
                text="Diabetic Retinopathy Risk Analysis",
                font=('Arial', 14, 'bold')
            )
            title_label.pack(pady=10)
            
            # Add risk level
            risk_frame = ttk.LabelFrame(analysis_window, text="Risk Assessment")
            risk_frame.pack(fill="x", padx=10, pady=5)
            
            risk_text = "Your risk of Diabetic Retinopathy is: "
            risk_level = "High Risk" if result.get('prediction', 0) == 1 else "Low Risk"
            risk_color = "#d9534f" if result.get('prediction', 0) == 1 else "#5cb85c"
            
            ttk.Label(
                risk_frame, 
                text=risk_text + risk_level,
                font=('Arial', 12, 'bold'),
                foreground=risk_color
            ).pack(pady=5)
            
            ttk.Label(
                risk_frame,
                text=f"Probability: {result.get('probability', 0) * 100:.1f}%",
                font=('Arial', 11)
            ).pack(pady=5)
            
            # Add causal analysis if available
            if 'causal_analysis' in result:
                analysis_frame = ttk.LabelFrame(analysis_window, text="Analysis")
                analysis_frame.pack(fill="both", expand=True, padx=10, pady=5)
                
                analysis_text = ttk.Label(
                    analysis_frame,
                    text=result['causal_analysis'],
                    wraplength=750,
                    justify='left',
                    padding=10
                )
                analysis_text.pack(fill="both", expand=True)
            
            # Add close button
            close_btn = ttk.Button(
                analysis_window,
                text="Close",
                command=analysis_window.destroy
            )
            close_btn.pack(pady=10)
            
        except Exception as e:
            logger.error(f"Error showing detailed analysis: {str(e)}", exc_info=True)
            messagebox.showerror("Error", f"Failed to display detailed analysis: {str(e)}")
    
    def preprocess_evidence(self, evidence):
        """Preprocess the input evidence to match the training data format."""
        # Create a copy to avoid modifying the original
        processed = evidence.copy()
        
        # Define the same discretization bins as in training
        discretized_features = {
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
        
        # Apply the same discretization as in training
        for feature, bins in discretized_features.items():
            if feature in processed:
                # Convert to numeric
                value = float(processed[feature])
                # Find which bin the value falls into
                bin_idx = np.digitize(value, bins) - 1
                bin_idx = max(0, min(bin_idx, len(bins)-2))  # Ensure within range
                processed[feature] = f'cat_{bin_idx}'
        
        # Process categorical variables
        if 'Smoking_Lifestyle' in processed:
            processed['Smoking_Lifestyle'] = 'cat_' + processed['Smoking_Lifestyle'].replace(' ', '_')
        if 'Family_History_DR' in processed:
            processed['Family_History_DR'] = f'cat_{processed["Family_History_DR"]}'
        
        return processed
    
    def update_risk_factors(self, evidence, probability):
        """Update the risk factors display."""
        risk_factors = []
        
        # Blood Sugar Control
        hba1c = float(evidence['HbA1c_Level'])
        if hba1c > 7.0:
            risk_factors.append(f"Elevated HbA1c level ({hba1c:.1f}%)")
            
        # Diabetes Duration
        duration = float(evidence['Duration_of_Diabetes_Years'])
        if duration > 10:
            risk_factors.append(f"Long duration of diabetes ({duration:.1f} years)")
            
        # Blood Pressure
        systolic = float(evidence['Systolic_BP'])
        diastolic = float(evidence['Diastolic_BP'])
        if systolic > 140 or diastolic > 90:
            risk_factors.append(f"High blood pressure ({systolic:.0f}/{diastolic:.0f} mmHg)")
            
        # Lifestyle Factors
        if evidence['Smoking_Lifestyle'] == 'Current Smoker':
            risk_factors.append("Current smoker")
        elif evidence['Smoking_Lifestyle'] == 'Former Smoker':
            risk_factors.append("Former smoker (increased risk remains)")
            
        # Family History
        if evidence['Family_History_DR'] == '1':
            risk_factors.append("Family history of diabetic retinopathy")
            
        # Weight and Metabolism
        bmi = float(evidence['BMI'])
        if bmi >= 30:
            risk_factors.append(f"High BMI ({bmi:.1f} kg/m² - Obese)")
        elif bmi >= 25:
            risk_factors.append(f"Elevated BMI ({bmi:.1f} kg/m² - Overweight)")
            
        # Lipid Profile
        cholesterol = float(evidence['Cholesterol'])
        if cholesterol > 240:
            risk_factors.append(f"High cholesterol ({cholesterol:.0f} mg/dL - High risk)")
        elif cholesterol > 200:
            risk_factors.append(f"Borderline high cholesterol ({cholesterol:.0f} mg/dL)")
            
        # Triglycerides
        triglycerides = float(evidence.get('Triglycerides', 0))
        if triglycerides > 200:
            risk_factors.append(f"High triglycerides ({triglycerides:.0f} mg/dL)")
            
        # Kidney Function
        microalbumin = float(evidence.get('Microalbuminuria_Creatinine', 0))
        if microalbumin > 30:
            risk_factors.append(f"Elevated microalbumin/creatinine ratio ({microalbumin:.0f} mg/g)")
            
        # Blood Sugar (Fasting)
        fasting_glucose = float(evidence.get('Fasting_Blood_Sugar', 0))
        if fasting_glucose >= 126:
            risk_factors.append(f"Elevated fasting blood glucose ({fasting_glucose:.0f} mg/dL)")
        elif fasting_glucose >= 100:
            risk_factors.append(f"Borderline high fasting glucose ({fasting_glucose:.0f} mg/dL)")
            
        # Age-related risk
        age = float(evidence.get('Age', 0))
        if age >= 60:
            risk_factors.append(f"Age {int(age)}+ years (increased risk)")
        
        # Format the output
        if risk_factors:
            self.risk_factors_text.set("• " + "\n• ".join(risk_factors))
        else:
            self.risk_factors_text.set("No significant risk factors identified.")
    
    def update_visualization(self, probability, color):
        """Update the risk visualization."""
        try:
            # Check if viz_frame exists
            if not hasattr(self, 'viz_frame') or not self.viz_frame.winfo_exists():
                logger.warning("Visualization frame not available")
                return
                
            # Clear previous visualization
            for widget in self.viz_frame.winfo_children():
                widget.destroy()
            
            # Create figure with constrained layout
            fig = plt.Figure(figsize=(8, 2), constrained_layout=True)
            ax = fig.add_subplot(111)
            
            # Create horizontal bar
            ax.barh(['Risk Level'], [1], color='#e0e0e0', height=0.5)
            ax.barh(['Risk Level'], [probability], color=color, height=0.5)
            
            # Set limits and labels
            ax.set_xlim(0, 1)
            ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
            ax.set_xticklabels(['0%', '25%', '50%', '75%', '100%'])
            ax.set_title('Risk Probability', pad=10)
            
            # Remove y-axis
            ax.get_yaxis().set_visible(False)
            
            # Add text annotation
            ax.text(0.5, 0, f"{probability*100:.1f}%", 
                   ha='center', va='center', color='white', fontweight='bold')
            
            # Add threshold markers
            for x in [0.4, 0.7]:
                ax.axvline(x=x, color='gray', linestyle='--', alpha=0.5)
            
            # Add legend
            ax.legend(['Risk Level'], loc='upper right')
            
            # Embed in Tkinter
            canvas = FigureCanvasTkAgg(fig, master=self.viz_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
            
            # Store references to prevent garbage collection
            self._fig = fig
            self._canvas = canvas
            
        except Exception as e:
            logger.error(f"Error in update_visualization: {str(e)}")
            # Fallback to a simple label if visualization fails
            error_label = ttk.Label(
                self.viz_frame,
                text="Could not generate visualization",
                foreground='red'
            )
            error_label.pack(pady=20)

def main():
    try:
        logger.info("Starting application...")
        
        # Create root window
        root = tk.Tk()
        
        # Create a dummy model for testing
        class DummyModel:
            """Dummy model to test GUI without actual ML"""
            def predict(self, evidence):
                return {
                    'prediction': 1 if evidence.get('HbA1c_Level', 0) > 7 else 0,
                    'probability': min(evidence.get('HbA1c_Level', 0)/10, 1),
                    'risk_factors': [
                        {'factor': 'High HbA1c Level', 'value': evidence.get('HbA1c_Level', 0), 
                         'explanation': 'High blood sugar levels can damage blood vessels in the retina', 
                         'recommendation': 'Consult with your doctor to better manage your blood sugar levels'},
                        {'factor': 'Blood Pressure', 'value': evidence.get('Systolic_BP', 0), 
                         'explanation': 'High blood pressure can worsen diabetic retinopathy', 
                         'recommendation': 'Monitor and manage your blood pressure regularly'},
                        {'factor': 'Cholesterol', 'value': evidence.get('Cholesterol', 0), 
                         'explanation': 'High cholesterol can contribute to blood vessel damage', 
                         'recommendation': 'Maintain a healthy diet and exercise regularly'}
                    ]
                }
        
        app = DRApp(root, DummyModel())
        
        # Set window size to 90% of screen size
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        window_width = int(screen_width * 0.9)
        window_height = int(screen_height * 0.9)
        center_x = int((screen_width - window_width) / 2)
        center_y = int((screen_height - window_height) / 2)
        root.geometry(f'{window_width}x{window_height}+{center_x}+{center_y}')
        root.minsize(1000, 700)  # Set minimum size to ensure usability
        
        # Start the application
        root.mainloop()
        
    except Exception as e:
        error_msg = f"Application error: {str(e)}"
        logger.error(error_msg, exc_info=True)
        messagebox.showerror("Error", f"An unexpected error occurred: {str(e)}")

if __name__ == "__main__":
    main()