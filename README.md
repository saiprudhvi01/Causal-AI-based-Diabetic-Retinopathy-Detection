# Causal AI-based Diabetic Retinopathy Detection

A Streamlit web application for detecting diabetic retinopathy risk factors using Causal AI models.

## Features
- Patient risk assessment for diabetic retinopathy
- Interactive data visualization
- Patient record management
- Risk factor analysis
- PDF report generation

## Prerequisites
- Python 3.8+
- pip (Python package manager)

## Installation

1. Clone the repository:
```bash
git clone https://github.com/saiprudhvi01/Causal-AI-based-Diabetic-Retinopathy-Detection.git
cd Causal-AI-based-Diabetic-Retinopathy-Detection
```

2. Create and activate a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install the required packages:
```bash
pip install -r requirements.txt
```

## Running the Application

Start the Streamlit app with:
```bash
streamlit run app.py
```

Then open your web browser and navigate to `http://localhost:8501`

## Deployment

This application can be deployed on Streamlit Cloud for free:

1. Push your code to GitHub
2. Sign up at [Streamlit Cloud](https://streamlit.io/cloud)
3. Click 'New App' and connect your GitHub repository
4. Select the main branch and set the main file to `app.py`
5. Click 'Deploy!'

## Project Structure

- `app.py` - Main Streamlit application
- `database.py` - Database operations
- `cbn_diabetic_retinopathy.py` - Causal Bayesian Network model
- `train_model.py` - Script for training the model
- `predict_app.py` - Prediction module
- `requirements.txt` - Python dependencies

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
