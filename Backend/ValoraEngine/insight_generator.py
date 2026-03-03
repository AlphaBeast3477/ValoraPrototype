from sqlalchemy.orm import Session
from models import CalculatedKPI, RestaurantProfile, RawSurvey
from sqlalchemy import desc

def generate_targeted_insight(db: Session, restaurant_id: int):
    # 1. Fetch the Personal Context
    profile = db.query(RestaurantProfile).filter(RestaurantProfile.id == restaurant_id).first()
    
    if not profile:
        return "Please set up your Restaurant Profile first so I can give you targeted advice!"

    # 2. Fetch the last 10 days of KPI data 
    # We join with RawSurvey to get the dates if needed
    history = db.query(CalculatedKPI)\
                .join(RawSurvey)\
                .filter(RawSurvey.restaurant_id == restaurant_id)\
                .order_by(desc(CalculatedKPI.id))\
                .limit(10)\
                .all()

    if not history:
        return "I need at least one day of business data to provide an analysis. Please fill out the survey!"

    # 3. Format the Trend Data into a readable string for Gemini
    # We reverse it so the AI sees oldest -> newest
    trend_data = []
    for entry in reversed(history):
        stats = (
            f"Margin: {entry.gross_margin_pct*100:.1f}%, "
            f"CAC: ${entry.cac:.2f}, "
            f"Avg Spend: ${entry.avg_rev_per_cust:.2f}, "
            f"Labor Ratio: {entry.labor_cost_ratio*100:.1f}%"
        )
        trend_data.append(stats)
    
    history_string = "\n".join(trend_data)

    # 4. Construct the Master Prompt
    # This is where we force the AI to be "Local" and "Specific"
    prompt = f"""
    You are Valora, a elite business consultant for the restaurant industry. 
    Your client is '{profile.restaurant_name}', a {profile.cuisine_type} in {profile.location_city}.
    
    CLIENT PROFILE:
    - Style: {profile.service_style}
    - Target Audience: {profile.target_audience}
    - Current Focus/Challenge: {profile.current_biggest_challenge}

    DATA TREND (Last 10 Records, Oldest to Newest):
    {history_string}

    TASK:
    1. Identify the most important trend in the numbers (e.g., is CAC rising while Spend is flat?).
    2. Provide 3 high-impact, context-aware strategies. 
    3. Be hyper-local. If they are in {profile.location_city}, mention factors like local competition, climate/seasons, or specific local demographics (like students or commuters) where relevant.
    4. Keep the tone supportive but "straight-talk" (e.g., "Your labor costs are eating your profit; here is how to fix it").
    """
    
    return prompt