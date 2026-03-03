from sqlalchemy.orm import Session
from models import RawSurvey, CalculatedKPI, RestaurantProfile

def process_daily_kpis(db: Session, data: dict, restaurant_id: int):
    """
    Takes layman inputs, calculates KPIs, and persists both to the DB.
    """

    # 1. Fetch profile
    profile = db.query(RestaurantProfile).filter(RestaurantProfile.id == restaurant_id).first()
    
    # 2. Hard-defensive coding: handle missing profile OR missing value
    if profile and profile.monthly_fixed_costs is not None:
        monthly_fixed = float(profile.monthly_fixed_costs)
    else:
        # If this hits, it means the ID you're using for the survey 
        # doesn't have a profile saved yet.
        monthly_fixed = 0.0
        print(f"DEBUG: No profile found for ID {restaurant_id}. Defaulting rent to 0.")

    daily_fixed = monthly_fixed / 30

    # 1. Extract values with safety defaults
    sales = float(data.get("total_sales", 0))
    cust_count = int(data.get("cust_count", 0)) or 1
    inventory = float(data.get("inventory_spend", 0))
    labor = float(data.get("employee_costs", 0))
    rent_fixed = float(data.get("rent_maintenance", 0))
    ads = float(data.get("ads_spend", 0))
    new_guests = int(data.get("new_cust_count", 0)) or 1

    # 2. Save Raw Survey
    new_survey = RawSurvey(
        restaurant_id=restaurant_id,
        **data
    )
    db.add(new_survey)
    db.commit()
    db.refresh(new_survey)

    # 3. Calculate Metrics
    avg_spend = sales / cust_count
    gross_margin = (sales - inventory) / sales if sales > 0 else 0
    labor_ratio = labor / sales if sales > 0 else 0
    food_cost_ratio = inventory / sales if sales > 0 else 0
    total_costs = inventory + labor + daily_fixed
    net_profit = sales - total_costs
    
    # Break-even = Fixed Costs / Gross Margin %
    # (Using a 10% floor for margin to avoid infinite numbers)
    margin_floor = max(gross_margin, 0.1)
    break_even = (rent_fixed + labor) / margin_floor
    
    cac = ads / new_guests

    # 4. Save Calculated KPIs
    kpi_record = CalculatedKPI(
        survey_id=new_survey.id,
        avg_rev_per_cust=avg_spend,
        gross_margin_pct=gross_margin,
        labor_cost_ratio=labor_ratio,
        food_cost_ratio=food_cost_ratio,
        break_even_point=break_even,
        cac=cac
    )
    db.add(kpi_record)
    db.commit()
    
    return {
        "avg_rev_per_cust": avg_spend,
        "gross_margin_pct": gross_margin,
        "net_profit_daily": net_profit,
        "cac": cac
    }