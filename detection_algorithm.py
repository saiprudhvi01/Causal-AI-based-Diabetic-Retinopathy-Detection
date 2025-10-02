"""
Diabetic Retinopathy Detection Algorithm
Rule-based scoring system for risk assessment
"""

def calculate_risk_score(features):
    """
    Calculate diabetic retinopathy risk score based on patient features

    Args:
        features (dict): Dictionary containing patient features

    Returns:
        float: Risk score between 0-100
    """
    score = 0.0

    # Age group scoring (0-15 points)
    age_scores = {
        'Below 40': 5,
        '40–50': 10,
        '50–60': 12,
        'Above 60': 15
    }
    score += age_scores.get(features.get('age_group', 'Below 40'), 5)

    # Blood sugar control scoring (0-25 points)
    sugar_scores = {
        'Good': 5,
        'Average': 15,
        'Poor': 25
    }
    score += sugar_scores.get(features.get('blood_sugar_control', 'Average'), 15)

    # Vision problems scoring (0-20 points)
    vision_scores = {
        'None': 0,
        'Blurred': 15,
        'Temporary vision loss': 20
    }
    score += vision_scores.get(features.get('vision_problems', 'None'), 0)

    # Eye pain scoring (0-10 points)
    if features.get('eye_pain') == 'Yes':
        score += 10

    # Floaters/dark spots scoring (0-15 points)
    if features.get('floaters') == 'Yes':
        score += 15

    # Hypertension scoring (0-10 points)
    if features.get('hypertension') == 'Yes':
        score += 10

    # Obesity scoring (0-8 points)
    if features.get('obesity') == 'Yes':
        score += 8

    # Smoking scoring (0-12 points)
    if features.get('smoking') == 'Yes':
        score += 12

    # Family history scoring (0-10 points)
    if features.get('family_history') == 'Yes':
        score += 10

    # Physical activity scoring (0-5 points)
    activity_scores = {
        'Regular': 2,
        'Moderate': 3,
        'Sedentary': 5
    }
    score += activity_scores.get(features.get('physical_activity', 'Moderate'), 3)

    # Vision test score adjustment (if available)
    if 'vision_test_score' in features:
        vision_score = features['vision_test_score']
        if vision_score < 3:  # Poor vision test performance
            score += 10
        elif vision_score < 6:
            score += 5

    # Contrast test score adjustment (if available)
    if 'contrast_test_score' in features:
        contrast_score = features['contrast_test_score']
        if contrast_score < 2:  # Poor contrast sensitivity
            score += 8
        elif contrast_score < 4:
            score += 4

    # Cap the score at 100
    return min(score, 100.0)

def get_risk_category(risk_score):
    """
    Categorize risk score into risk levels

    Args:
        risk_score (float): Risk score between 0-100

    Returns:
        str: Risk category
    """
    if risk_score <= 30:
        return 'Low Risk'
    elif risk_score <= 60:
        return 'Moderate Risk'
    else:
        return 'High Risk'

def get_feature_contributions(features):
    """
    Get the contribution of each feature to the risk score

    Args:
        features (dict): Dictionary containing patient features

    Returns:
        dict: Feature contributions to risk score
    """
    contributions = {}

    # Age group contribution
    age_scores = {
        'Below 40': 5,
        '40–50': 10,
        '50–60': 12,
        'Above 60': 15
    }
    contributions['age_group'] = age_scores.get(features.get('age_group', 'Below 40'), 5)

    # Blood sugar control contribution
    sugar_scores = {
        'Good': 5,
        'Average': 15,
        'Poor': 25
    }
    contributions['blood_sugar_control'] = sugar_scores.get(features.get('blood_sugar_control', 'Average'), 15)

    # Vision problems contribution
    vision_scores = {
        'None': 0,
        'Blurred': 15,
        'Temporary vision loss': 20
    }
    contributions['vision_problems'] = vision_scores.get(features.get('vision_problems', 'None'), 0)

    # Eye pain contribution
    contributions['eye_pain'] = 10 if features.get('eye_pain') == 'Yes' else 0

    # Floaters contribution
    contributions['floaters'] = 15 if features.get('floaters') == 'Yes' else 0

    # Hypertension contribution
    contributions['hypertension'] = 10 if features.get('hypertension') == 'Yes' else 0

    # Obesity contribution
    contributions['obesity'] = 8 if features.get('obesity') == 'Yes' else 0

    # Smoking contribution
    contributions['smoking'] = 12 if features.get('smoking') == 'Yes' else 0

    # Family history contribution
    contributions['family_history'] = 10 if features.get('family_history') == 'Yes' else 0

    # Physical activity contribution
    activity_scores = {
        'Regular': 2,
        'Moderate': 3,
        'Sedentary': 5
    }
    contributions['physical_activity'] = activity_scores.get(features.get('physical_activity', 'Moderate'), 3)

    return contributions
