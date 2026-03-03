from sqlalchemy import Column, Integer, String, JSON, DateTime, ForeignKey, Float
from database import Base
import datetime

class RestaurantReport(Base):
    __tablename__ = "restaurant_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String)
    raw_data = Column(JSON)
    ai_insights = Column(JSON)

class RawSurvey(Base):
    __tablename__ = "raw_surveys"
    id = Column(Integer, primary_key=True)
    restaurant_id = Column(Integer)
    # Layman inputs
    cust_count = Column(Integer)
    total_sales = Column(Float)
    inventory_spend = Column(Float)
    employee_costs = Column(Float)
    rent_maintenance = Column(Float)
    ads_spend = Column(Float)
    new_cust_count = Column(Integer)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class CalculatedKPI(Base):
    __tablename__ = "restaurant_kpis"
    id = Column(Integer, primary_key=True)
    survey_id = Column(Integer, ForeignKey("raw_surveys.id"))
    
    # Computed metrics
    avg_rev_per_cust = Column(Float)
    gross_margin_pct = Column(Float)
    labor_cost_ratio = Column(Float)
    food_cost_ratio = Column(Float)
    break_even_point = Column(Float)
    cac = Column(Float)

class RestaurantProfile(Base):
    __tablename__ = "restaurant_profiles"
    
    id = Column(Integer, primary_key=True)
    restaurant_name = Column(String)
    location_city = Column(String)
    cuisine_type = Column(String)  # e.g., Fast Casual, Fine Dining
    target_audience = Column(String) # e.g., Students, Business Professionals
    service_style = Column(String) # e.g., Takeout-heavy, Sit-down
    monthly_fixed_costs = Column(Float, default=0.0)
    current_biggest_challenge = Column(String)

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    # Link the user to their restaurant
    restaurant_id = Column(Integer, ForeignKey("restaurant_profiles.id"))