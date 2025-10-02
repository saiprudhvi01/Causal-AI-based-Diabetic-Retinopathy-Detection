from flask import Flask, render_template, request, jsonify
import os
from detection_algorithm import calculate_risk_score, get_risk_category, get_feature_contributions
from causal_ai import create_causal_dag, get_top_causal_factor, generate_dynamic_explanation
from wellness_tracker import calculate_wellness_score
import json

app = Flask(__name__)

@app.route('/')
def index():
    """Main page with input form"""
    return render_template('index.html')

@app.route('/api/predict', methods=['POST'])
def predict():
    """API endpoint for risk prediction"""
    try:
        data = request.get_json()

        # Extract form data
        features = {
            'age_group': data.get('age_group'),
            'diabetes_duration': data.get('diabetes_duration'),
            'blood_sugar_control': data.get('blood_sugar_control'),
            'vision_problems': data.get('vision_problems'),
            'eye_pain': data.get('eye_pain'),
            'floaters': data.get('floaters'),
            'hypertension': data.get('hypertension'),
            'obesity': data.get('obesity'),
            'smoking': data.get('smoking'),
            'family_history': data.get('family_history'),
            'physical_activity': data.get('physical_activity'),
            'sleep_quality': data.get('sleep_quality', 3),
            'stress_level': data.get('stress_level', 3),
            'activity_frequency': data.get('activity_frequency', 'Moderate')
        }

        # Calculate risk score
        risk_score = calculate_risk_score(features)

        # Get risk category
        risk_category = get_risk_category(risk_score)

        # Generate causal analysis
        causal_dag = create_causal_dag(features)
        top_causal_factor = get_top_causal_factor(features)
        causal_explanation = generate_dynamic_explanation(features, top_causal_factor)

        # Calculate wellness score
        wellness_score = calculate_wellness_score(features)

        # Prepare response
        response = {
            'risk_score': risk_score,
            'risk_category': risk_category,
            'causal_dag': causal_dag,
            'top_causal_factor': top_causal_factor,
            'causal_explanation': causal_explanation,
            'wellness_score': wellness_score,
            'prevention_plan': generate_prevention_plan(risk_category, top_causal_factor, wellness_score['total_score']),
            'feature_contributions': get_feature_contributions(features)
        }

        return jsonify(response)

    except Exception as e:
        return jsonify({'error': str(e)}), 400

def generate_prevention_plan(risk_category, top_causal_factor, wellness_score):
    """Generate personalized prevention plan"""
    plan = {
        'risk_level': risk_category,
        'top_concern': top_causal_factor,
        'recommendations': []
    }

    # Basic recommendations based on risk level
    if risk_category == 'High Risk':
        plan['recommendations'].extend([
            'Schedule immediate eye examination with an ophthalmologist',
            'Monitor blood sugar levels multiple times daily',
            'Consult with healthcare provider about retinopathy risk',
            'Consider comprehensive diabetic eye screening'
        ])
    elif risk_category == 'Moderate Risk':
        plan['recommendations'].extend([
            'Schedule eye examination within 3 months',
            'Improve blood sugar control through diet and exercise',
            'Monitor vision changes regularly',
            'Consider lifestyle modifications'
        ])
    else:
        plan['recommendations'].extend([
            'Continue regular diabetic eye screenings',
            'Maintain good blood sugar control',
            'Schedule annual comprehensive eye exam',
            'Monitor for any vision changes'
        ])

    # Add causal factor specific recommendations
    if top_causal_factor == 'blood_sugar_control':
        plan['recommendations'].append('Focus on maintaining stable blood glucose levels through medication adherence and regular monitoring')
    elif top_causal_factor == 'vision_problems':
        plan['recommendations'].append('Regular vision monitoring and prompt reporting of changes to your eye care provider')

    # Add wellness-based recommendations
    if wellness_score < 6:
        plan['recommendations'].extend([
            'Improve sleep quality (aim for 7-8 hours nightly)',
            'Practice stress management techniques',
            'Increase physical activity levels'
        ])

    return plan

@app.route('/tests')
def tests():
    """Health tests page"""
    return render_template('tests.html')

@app.route('/results')
def results():
    """Results page"""
    return render_template('results.html')

@app.route('/wellness')
def wellness():
    """Wellness tools page"""
    return render_template('wellness.html')

@app.route('/api/vision-test', methods=['POST'])
def vision_test():
    """API endpoint for vision test scoring"""
    data = request.get_json()
    answers = data.get('answers', [])
    score = sum(1 for ans in answers if ans.get('correct', False))
    return jsonify({'score': score, 'max_score': len(answers)})

@app.route('/api/contrast-test', methods=['POST'])
def contrast_test():
    """API endpoint for contrast sensitivity test scoring"""
    data = request.get_json()
    answers = data.get('answers', [])
    score = sum(1 for ans in answers if ans.get('correct', False))
    return jsonify({'score': score, 'max_score': len(answers)})

if __name__ == '__main__':
    # For Render deployment, use PORT environment variable
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
