import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from ..tooltip import ToolTip
import logging

logger = logging.getLogger(__name__)

class MainWindow:
    """Main application window for the Diabetic Retinopathy Risk Predictor."""
    
    def __init__(self, root, model):
        """Initialize the main window.
        
        Args:
            root: The root Tkinter window
            model: The prediction model to use
        """
        self.root = root
        self.model = model
        self._setup_window()
        self._create_widgets()
        self._setup_layout()
    
    def _setup_window(self):
        """Configure the main window properties."""
        self.root.title("Diabetic Retinopathy Risk Predictor")
        self.root.configure(bg="#f0f0f0")
        self.root.state('zoomed')
        self.root.minsize(1000, 700)
        
        # Configure styles
        self.style = ttk.Style()
        self.style.configure('TLabel', background="#f0f0f0", font=('Arial', 10))
        self.style.configure('Header.TLabel', font=('Arial', 16, 'bold'))
        self.style.configure('Accent.TButton', font=('Arial', 10, 'bold'),
                           background="#4CAF50", foreground='white')
        self.style.configure('TFrame', background="#f0f0f0")
    
    def _create_widgets(self):
        """Create and initialize all UI widgets."""
        # Header
        self.header = ttk.Label(
            self.root, 
            text="Diabetic Retinopathy Risk Assessment Tool", 
            style='Header.TLabel'
        )
        
        # Input section
        self.input_frame = self._create_input_section()
        
        # Result section
        self.result_frame, self.result_text, self.risk_canvas_frame = self._create_result_section()
        
        # Footer
        self.footer = ttk.Label(
            self.root,
            text="This tool provides a risk assessment and should not be used as a substitute for professional medical advice.",
            wraplength=800,
            foreground='#666666',
            font=('Arial', 9)
        )
    
    def _setup_layout(self):
        """Set up the layout of widgets in the main window."""
        self.header.pack(pady=15)
        self.input_frame.pack(fill=tk.X, padx=20, pady=10)
        self.result_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        self.footer.pack(side=tk.BOTTOM, pady=10)
    
    def _create_input_section(self):
        """Create the input form section."""
        frame = ttk.LabelFrame(
            self.root,
            text="Patient Information",
            padding=15
        )
        
        # Input fields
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
        
        self.input_vars = {}
        for i, (label_text, var_name) in enumerate(fields):
            ttk.Label(frame, text=label_text).grid(row=i, column=0, sticky="w", padx=5, pady=2)
            var = tk.StringVar()
            ttk.Entry(frame, textvariable=var, width=15).grid(row=i, column=1, padx=5, pady=2)
            self.input_vars[var_name] = var
        
        # Smoking status
        self.smoking_status = tk.StringVar(value="Non-smoker")
        sm_frame = ttk.LabelFrame(frame, text="Smoking Status", padding=5)
        sm_frame.grid(row=0, column=2, rowspan=3, padx=20, pady=5, sticky="n")
        for i, val in enumerate(["Non-smoker", "Former Smoker", "Current Smoker"]):
            ttk.Radiobutton(sm_frame, text=val, variable=self.smoking_status, value=val).pack(anchor='w', pady=2)
        
        # Family history
        self.family_history = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            frame, 
            text="Family History of Diabetic Retinopathy", 
            variable=self.family_history
        ).grid(row=4, column=2, padx=10, pady=5, sticky='w')
        
        # Predict button
        predict_btn = ttk.Button(
            frame, 
            text="Assess Risk", 
            style='Accent.TButton', 
            command=self.predict_risk
        )
        predict_btn.grid(row=6, column=0, columnspan=2, pady=15)
        ToolTip(predict_btn, text="Click to assess risk")
        
        return frame
    
    def _create_result_section(self):
        """Create the result display section."""
        frame = ttk.LabelFrame(
            self.root,
            text="Risk Assessment Results",
            padding=15
        )
        
        # Result text
        result_text = tk.StringVar()
        result_text.set("Please enter patient data and click 'Assess Risk'")
        ttk.Label(
            frame, 
            textvariable=result_text, 
            wraplength=1000, 
            font=('Arial', 11)
        ).pack(anchor='w', pady=5)
        
        # Canvas for visualizations
        canvas_frame = ttk.Frame(frame)
        canvas_frame.pack(fill="both", expand=True, pady=10)
        
        return frame, result_text, canvas_frame
    
    def predict_risk(self):
        """Predict the risk of diabetic retinopathy based on input data."""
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
    
    def update_visuals(self, result):
        """Update the visualization with prediction results.
        
        Args:
            result (dict): The prediction results from the model
        """
        # Update text
        risk_level = "High Risk" if result['prediction'] == 1 else "Low Risk"
        prob = result.get('probability', 0) * 100
        self.result_text.set(f"Risk Level: {risk_level} | Probability: {prob:.1f}%")

        # Clear previous canvas
        for widget in self.risk_canvas_frame.winfo_children():
            widget.destroy()

        # Create figure with two subplots
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        fig.patch.set_facecolor('#f0f0f0')
        fig.set_tight_layout(True)

        # Pie chart
        ax1.pie(
            [result['probability'], 1 - result['probability']],
            labels=[f'{risk_level}\n{prob:.1f}%', ''],
            colors=['#d9534f' if result['prediction'] else '#5cb85c', '#f0f0f0'],
            startangle=90, 
            wedgeprops={'edgecolor': 'white'}
        )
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

        # Create canvas and add to frame
        canvas = FigureCanvasTkAgg(fig, master=self.risk_canvas_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        
        # Add navigation toolbar
        toolbar = NavigationToolbar2Tk(canvas, self.risk_canvas_frame)
        toolbar.update()
        canvas.get_tk_widget().pack(fill="both", expand=True)
