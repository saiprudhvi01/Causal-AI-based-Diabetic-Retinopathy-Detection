"""
Wellness Tracker Module
Calculates wellness scores based on lifestyle factors
"""

def calculate_wellness_score(features):
    """
    Calculate overall wellness score based on sleep, stress, and activity

    Args:
        features (dict): Dictionary containing patient features

    Returns:
        dict: Wellness score and breakdown
    """
    # Sleep quality scoring (1-5 scale, higher is better)
    sleep_score = features.get('sleep_quality', 3)

    # Stress level scoring (1-5 scale, lower is better)
    stress_score = features.get('stress_level', 3)
    # Invert stress score since lower stress is better
    stress_wellness = 6 - stress_score

    # Physical activity scoring
    activity_scores = {
        'None': 1,
        'Rarely': 2,
        'Often': 4,
        'Regular': 5,
        'Moderate': 3  # Default fallback
    }
    activity_score = activity_scores.get(features.get('activity_frequency', 'Moderate'), 3)

    # Calculate total wellness score (1-15 scale)
    total_score = sleep_score + stress_wellness + activity_score

    # Categorize wellness level
    if total_score >= 12:
        wellness_level = "Excellent"
    elif total_score >= 9:
        wellness_level = "Good"
    elif total_score >= 6:
        wellness_level = "Moderate"
    else:
        wellness_level = "Poor"

    return {
        'total_score': total_score,
        'wellness_level': wellness_level,
        'breakdown': {
            'sleep_score': sleep_score,
            'stress_wellness': stress_wellness,
            'activity_score': activity_score
        }
    }

def get_wellness_recommendations(wellness_score):
    """
    Generate wellness improvement recommendations

    Args:
        wellness_score (dict): Wellness score dictionary from calculate_wellness_score

    Returns:
        list: Personalized wellness recommendations
    """
    recommendations = []
    breakdown = wellness_score['breakdown']

    # Sleep recommendations
    if breakdown['sleep_score'] <= 2:
        recommendations.extend([
            "Aim for 7-8 hours of quality sleep each night",
            "Establish a consistent sleep schedule",
            "Create a relaxing bedtime routine",
            "Avoid screens at least 1 hour before bedtime"
        ])

    # Stress management recommendations
    if breakdown['stress_wellness'] <= 2:
        recommendations.extend([
            "Practice stress-reduction techniques like meditation or deep breathing",
            "Consider regular exercise to help manage stress levels",
            "Talk to friends, family, or a mental health professional",
            "Break large tasks into smaller, manageable steps"
        ])

    # Activity recommendations
    if breakdown['activity_score'] <= 2:
        recommendations.extend([
            "Start with 10-15 minutes of daily physical activity",
            "Choose activities you enjoy to make exercise sustainable",
            "Gradually increase activity levels over time",
            "Consider walking, swimming, or other low-impact exercises"
        ])

    # General wellness tips if overall score is low
    if wellness_score['total_score'] <= 8:
        recommendations.extend([
            "Focus on one wellness area at a time for sustainable improvement",
            "Track your progress to stay motivated",
            "Consider consulting healthcare providers for personalized advice",
            "Remember that small, consistent changes lead to big improvements"
        ])

    return recommendations

def get_wellness_impact_on_risk(wellness_score):
    """
    Estimate how wellness factors might impact retinopathy risk

    Args:
        wellness_score (dict): Wellness score dictionary

    Returns:
        dict: Risk impact assessment
    """
    total_score = wellness_score['total_score']

    if total_score >= 12:
        risk_impact = "Very Low - Excellent wellness significantly reduces retinopathy risk"
    elif total_score >= 9:
        risk_impact = "Low - Good wellness habits provide protective effects"
    elif total_score >= 6:
        risk_impact = "Moderate - Some wellness factors may increase risk"
    else:
        risk_impact = "High - Poor wellness significantly increases retinopathy risk"

    return {
        'risk_impact': risk_impact,
        'risk_modifier': max(-15, (6 - total_score) * 2)  # Negative values reduce risk score
    }
