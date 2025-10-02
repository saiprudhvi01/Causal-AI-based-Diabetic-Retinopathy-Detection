"""
Causal AI Module for Diabetic Retinopathy Risk Assessment
Simple causal graph implementation for feature importance analysis
"""

def create_causal_dag(features):
    """
    Create a causal DAG representing relationships between features and retinopathy risk

    Args:
        features (dict): Dictionary containing patient features

    Returns:
        dict: Causal DAG data structure for visualization
    """
    # Define the causal relationships
    nodes = [
        {"id": "diabetes", "label": "Diabetes", "type": "root"},
        {"id": "age", "label": "Age", "type": "demographic"},
        {"id": "sugar_control", "label": "Blood Sugar Control", "type": "management"},
        {"id": "lifestyle", "label": "Lifestyle Factors", "type": "behavioral"},
        {"id": "comorbidities", "label": "Comorbidities", "type": "health_conditions"},
        {"id": "symptoms", "label": "Eye Symptoms", "type": "symptoms"},
        {"id": "retinopathy_risk", "label": "Retinopathy Risk", "type": "outcome"}
    ]

    edges = [
        {"from": "diabetes", "to": "sugar_control"},
        {"from": "diabetes", "to": "comorbidities"},
        {"from": "age", "to": "sugar_control"},
        {"from": "sugar_control", "to": "retinopathy_risk"},
        {"from": "lifestyle", "to": "sugar_control"},
        {"from": "lifestyle", "to": "comorbidities"},
        {"from": "comorbidities", "to": "symptoms"},
        {"from": "comorbidities", "to": "retinopathy_risk"},
        {"from": "symptoms", "to": "retinopathy_risk"}
    ]

    # Calculate node weights based on feature values
    node_weights = calculate_node_weights(features)

    # Update node sizes based on importance
    for node in nodes:
        if node["id"] in node_weights:
            node["weight"] = node_weights[node["id"]]
            node["size"] = min(30 + node_weights[node["id"]] * 2, 60)

    return {
        "nodes": nodes,
        "edges": edges
    }

def calculate_node_weights(features):
    """
    Calculate weights for causal nodes based on feature values

    Args:
        features (dict): Dictionary containing patient features

    Returns:
        dict: Node weights for the causal graph
    """
    weights = {}

    # Blood sugar control weight (very high impact)
    sugar_scores = {
        'Good': 3,
        'Average': 7,
        'Poor': 10
    }
    weights["sugar_control"] = sugar_scores.get(features.get('blood_sugar_control', 'Average'), 7)

    # Lifestyle factors weight
    lifestyle_score = 0
    if features.get('smoking') == 'Yes':
        lifestyle_score += 4
    if features.get('obesity') == 'Yes':
        lifestyle_score += 3
    if features.get('physical_activity') == 'Sedentary':
        lifestyle_score += 3
    weights["lifestyle"] = lifestyle_score

    # Comorbidities weight
    comorbidity_score = 0
    if features.get('hypertension') == 'Yes':
        comorbidity_score += 5
    if features.get('family_history') == 'Yes':
        comorbidity_score += 3
    weights["comorbidities"] = comorbidity_score

    # Symptoms weight
    symptom_score = 0
    if features.get('vision_problems') != 'None':
        symptom_score += 4
    if features.get('eye_pain') == 'Yes':
        symptom_score += 3
    if features.get('floaters') == 'Yes':
        symptom_score += 3
    weights["symptoms"] = symptom_score

    # Age weight
    age_scores = {
        'Below 40': 2,
        '40–50': 4,
        '50–60': 6,
        'Above 60': 8
    }
    weights["age"] = age_scores.get(features.get('age_group', 'Below 40'), 2)

    return weights

def get_top_causal_factor(features):
    """
    Identify the most influential causal factor

    Args:
        features (dict): Dictionary containing patient features

    Returns:
        str: Description of the top causal factor
    """
    weights = calculate_node_weights(features)

    # Find the node with highest weight
    top_node = max(weights, key=weights.get)

    factor_descriptions = {
        "sugar_control": "Poor blood sugar control",
        "lifestyle": "Unhealthy lifestyle factors",
        "comorbidities": "Associated health conditions",
        "symptoms": "Current eye symptoms",
        "age": "Advanced age"
    }

    return factor_descriptions.get(top_node, "Multiple factors")

def generate_dynamic_explanation(features, top_factor):
    """
    Generate dynamic explanation based on actual feature values and risk contributions

    Args:
        features (dict): Dictionary containing patient features
        top_factor (str): The top causal factor identified

    Returns:
        list: Dynamic explanation points
    """
    explanations = []

    # Base explanation about the primary concern
    factor_explanations = {
        "blood_sugar_control": {
            "Poor": [
                "Your blood sugar control is identified as the primary risk factor.",
                f"Current control level: {features.get('blood_sugar_control', 'Average')} - this significantly impacts retinopathy development.",
                "Poor glycemic control causes damage to retinal blood vessels through chronic hyperglycemia.",
                "High blood sugar promotes abnormal blood vessel growth in the retina.",
                "Consistent high glucose levels accelerate diabetic retinopathy progression.",
                "Improving blood sugar management is the most impactful intervention you can make."
            ],
            "Average": [
                "Your blood sugar control is identified as the primary risk factor.",
                f"Current control level: {features.get('blood_sugar_control', 'Average')} - there's room for improvement.",
                "Even moderate elevations in blood sugar can contribute to retinal damage over time.",
                "Better glycemic control can significantly reduce your retinopathy risk.",
                "Regular monitoring and medication adherence are crucial for risk reduction.",
                "Work with your healthcare provider to optimize your diabetes management plan."
            ]
        },
        "vision_problems": {
            "Blurred": [
                "Your vision problems are identified as the primary risk factor.",
                f"Current vision issue: {features.get('vision_problems', 'Blurred')} - this indicates potential retinal involvement.",
                "Blurred vision may signal early diabetic retinopathy that needs immediate attention.",
                "Vision changes are important warning signs that should not be ignored.",
                "Early intervention when vision problems are detected can prevent permanent damage.",
                "Schedule an eye examination to assess the underlying cause of your vision changes."
            ],
            "Temporary vision loss": [
                "Your vision problems are identified as the primary risk factor.",
                f"Current vision issue: {features.get('vision_problems', 'Temporary vision loss')} - this is a serious warning sign.",
                "Temporary vision loss suggests significant retinal stress or damage.",
                "This symptom requires immediate medical attention from an eye care specialist.",
                "Such vision changes may indicate advanced stages of diabetic retinopathy.",
                "Prompt treatment can help preserve remaining vision and prevent further loss."
            ]
        },
        "lifestyle": [
            "Your lifestyle factors are identified as the primary risk area.",
            "Multiple lifestyle elements are contributing to your overall risk profile.",
            "Smoking, obesity, and sedentary lifestyle compound diabetic retinopathy risk.",
            "These factors create additional stress on blood vessels already damaged by diabetes.",
            "Lifestyle modifications can have a significant protective effect.",
            "Focus on smoking cessation, weight management, and regular physical activity."
        ],
        "comorbidities": [
            "Your associated health conditions are identified as the primary risk factor.",
            "Conditions like hypertension and family history are increasing your risk.",
            "These health conditions compound the vascular damage caused by diabetes.",
            "Managing comorbidities is essential for reducing retinopathy risk.",
            "Work with your healthcare team to optimize treatment of all health conditions.",
            "Comprehensive health management addresses multiple risk factors simultaneously."
        ],
        "age": [
            "Your age group is identified as the primary demographic risk factor.",
            f"Age group: {features.get('age_group', 'Unknown')} - older age increases retinopathy risk.",
            "Age-related changes in retinal tissues compound diabetic damage.",
            "Cumulative lifetime exposure to various risk factors increases likelihood.",
            "Regular screenings become increasingly important with advancing age.",
            "Comprehensive eye care helps manage both age-related and diabetic eye conditions."
        ]
    }

    # Get the appropriate explanation set
    factor_key = top_factor.lower().replace(" ", "_")
    control_level = features.get('blood_sugar_control', 'Average')
    vision_level = features.get('vision_problems', 'None')

    if factor_key == "poor_blood_sugar_control" and control_level in factor_explanations.get("blood_sugar_control", {}):
        explanations = factor_explanations["blood_sugar_control"][control_level]
    elif factor_key == "current_eye_symptoms" and vision_level in factor_explanations.get("vision_problems", {}):
        explanations = factor_explanations["vision_problems"][vision_level]
    elif factor_key in factor_explanations:
        explanations = factor_explanations[factor_key]
    else:
        # Default explanation
        explanations = [
            "Multiple factors are contributing to your retinopathy risk assessment.",
            "The identified primary concern area requires focused attention.",
            "Work with healthcare providers to address the main risk factors.",
            "Regular monitoring and appropriate interventions can reduce risk.",
            "Early detection and management lead to better outcomes.",
            "Comprehensive diabetes care includes eye health management."
        ]

    return explanations
