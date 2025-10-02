# Diabetic Retinopathy Risk Assessment Web App

A comprehensive AI-powered web application for assessing diabetic retinopathy risk through patient-observable features, causal AI analysis, and personalized prevention planning.

## Features

### 🏥 Risk Assessment
- **Patient Input Form**: 10+ observable features including age, diabetes duration, blood sugar control, vision problems, and lifestyle factors
- **Rule-Based Algorithm**: Sophisticated scoring system that calculates risk percentage (0-100%)
- **Risk Categorization**: Low Risk (0-30%), Moderate Risk (31-60%), High Risk (61-100%)

### 🧠 Causal AI Integration
- **Causal DAG Visualization**: Interactive directed acyclic graph showing feature relationships
- **Top Causal Factor Identification**: Identifies the most influential risk factor
- **Detailed Explanations**: 6+ point explanations of why factors matter and how to intervene

### 🧪 Health Tests
- **Vision Acuity Test**: Letter identification test for visual sharpness
- **Contrast Sensitivity Test**: Pattern recognition for subtle vision differences

### 💪 Wellness Tools
- **Eye Exercise Guide**: Timed exercises including blinking, focus shifting, and palming
- **Diet Planner**: Vitamin A and omega-3 rich foods for eye health
- **Lifestyle Checklist**: Daily habits tracking with progress indicators

### 📋 Prevention Planning
- **Personalized Recommendations**: Based on risk level, causal factors, and wellness score
- **Actionable Steps**: Specific, implementable prevention strategies

### 📊 Visualizations
- **Risk Gauge**: Circular meter showing risk percentage
- **Feature Contribution Bars**: Bar chart of each factor's impact
- **Wellness Score Meter**: Overall wellness assessment

## Tech Stack

- **Backend**: Python Flask
- **Frontend**: HTML5, CSS3, Bootstrap 5, Chart.js, Vanilla JavaScript
- **Deployment**: Render (with gunicorn)
- **Architecture**: RESTful API with Jinja2 templating

## Installation & Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd diabetic-retinopathy-app
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run locally**
   ```bash
   python app.py
   ```

4. **Deploy to Render**
   - Connect your GitHub repository to Render
   - Use the provided `requirements.txt` and `Procfile`
   - Set build command: `pip install -r requirements.txt`
   - Set start command: `gunicorn app:app`

## Project Structure

```
├── app.py                          # Main Flask application
├── detection_algorithm.py          # Risk scoring algorithm
├── causal_ai.py                    # Causal graph and explanations
├── wellness_tracker.py             # Wellness score calculations
├── templates/                      # HTML templates
│   ├── index.html                  # Main assessment form
│   ├── tests.html                  # Vision tests page
│   └── wellness.html               # Wellness tools page
├── static/                         # Static assets
│   └── css/                        # Custom stylesheets
├── requirements.txt                # Python dependencies
├── Procfile                        # Render deployment config
└── README.md                       # Project documentation
```

## API Endpoints

- `GET /` - Main assessment page
- `GET /tests` - Vision health tests
- `GET /wellness` - Eye wellness tools
- `POST /api/predict` - Risk prediction API
- `POST /api/vision-test` - Vision test scoring
- `POST /api/contrast-test` - Contrast sensitivity scoring

## Algorithm Details

### Risk Scoring
The application uses a weighted scoring system where each feature contributes points based on medical knowledge:

- **Age Groups**: 5-15 points (older = higher risk)
- **Diabetes Duration**: 10-30 points (longer = higher risk)
- **Blood Sugar Control**: 5-25 points (poor = higher risk)
- **Vision Problems**: 0-20 points (symptoms = higher risk)
- **Comorbidities**: 8-22 points (present = higher risk)

### Causal Analysis
Implements a simplified causal graph (DAG) that models relationships between:
- Root causes (diabetes, age)
- Mediating factors (duration, sugar control)
- Lifestyle influences (smoking, activity)
- Health outcomes (retinopathy risk)

## Browser Compatibility

- Chrome 80+
- Firefox 75+
- Safari 13+
- Edge 80+

## Mobile Responsive

The application is fully responsive and works on:
- Desktop computers
- Tablets
- Mobile phones

## Future Enhancements

- [ ] Image upload for retinal screening
- [ ] ML model integration for automated diagnosis
- [ ] Patient history tracking
- [ ] Healthcare provider portal
- [ ] Multi-language support
- [ ] Advanced data visualization

## Medical Disclaimer

This application provides educational information and risk assessment based on self-reported data. It is not a substitute for professional medical advice, diagnosis, or treatment. Always consult with qualified healthcare providers for proper eye care and diabetes management.

## License

This project is for educational and research purposes. Please ensure compliance with applicable healthcare regulations in your jurisdiction.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Support

For technical support or questions about the application, please create an issue in the repository or contact the development team.
