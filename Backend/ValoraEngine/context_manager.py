from sqlalchemy.orm import Session
from models import RestaurantProfile

def save_or_update_context(db: Session, profile_data: dict, restaurant_id: int):
    """
    Saves the personal context of the restaurant. 
    Updates the existing profile if it already exists.
    """
    print(profile_data)
    
    # Check if a profile already exists for this ID
    existing_profile = db.query(RestaurantProfile).filter(RestaurantProfile.id == restaurant_id).first()

    if existing_profile:
        # Update existing fields
        for key, value in profile_data.items():
            setattr(existing_profile, key, value)
        db.commit()
        db.refresh(existing_profile)
        return existing_profile
    else:
        # Create new profile
        new_profile = RestaurantProfile(
            id=restaurant_id,
            **profile_data
        )
        db.add(new_profile)
        db.commit()
        db.refresh(new_profile)
        return new_profile

def get_restaurant_context(db: Session, restaurant_id: int):
    """Simple getter for the AI prompt builder."""
    return db.query(RestaurantProfile).filter(RestaurantProfile.id == restaurant_id).first()