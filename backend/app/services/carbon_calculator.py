from decimal import Decimal
from typing import Dict, Tuple

# Carbon emission factors (kg CO2 per unit)
TRANSPORT_FACTORS: Dict[str, Decimal] = {
    # Car types (per km)
    "car_petrol": Decimal("0.21"),
    "car_diesel": Decimal("0.17"),
    "car_electric": Decimal("0.05"),
    "car_hybrid": Decimal("0.12"),
    # Two wheelers (per km)
    "motorcycle": Decimal("0.10"),
    "scooter": Decimal("0.06"),
    # Public transport (per km)
    "bus": Decimal("0.089"),
    "train": Decimal("0.041"),
    "metro": Decimal("0.025"),
    # Flights (per km)
    "flight_short": Decimal("0.15"),  # < 1500 km
    "flight_long": Decimal("0.10"),   # >= 1500 km
    # Default
    "default": Decimal("0.15"),
}

# Food emission factors (kg CO2 per day)
FOOD_FACTORS: Dict[str, Decimal] = {
    "vegan": Decimal("2.0"),
    "vegetarian": Decimal("3.0"),
    "pescatarian": Decimal("4.0"),
    "omnivore": Decimal("7.0"),
    "meat_heavy": Decimal("8.0"),
    "beef": Decimal("10.0"),
    "pork": Decimal("4.0"),
    "chicken": Decimal("3.0"),
    "fish": Decimal("2.5"),
    "default": Decimal("4.0"),
}

# Energy emission factors (kg CO2 per kWh)
ENERGY_FACTORS: Dict[str, Decimal] = {
    "electricity": Decimal("0.42"),
    "grid": Decimal("0.42"),
    "natural_gas": Decimal("0.20"),
    "lpg": Decimal("0.15"),
    "solar": Decimal("0.00"),
    "wind": Decimal("0.00"),
    "hydro": Decimal("0.00"),
    "renewable": Decimal("0.00"),
    "default": Decimal("0.42"),
}

# Unit mappings for distance
DISTANCE_UNITS = ["km", "miles", "km", "meter", "m"]
FOOD_UNITS = ["day", "meal", "portion", "serving", "kg"]
ENERGY_UNITS = ["kWh", "unit", "kwH", "kilowatt"]


def get_transport_emission(subtype: str, value: float) -> Decimal:
    """Calculate CO2 emission for transport activities."""
    subtype_lower = subtype.lower().replace("-", "_").replace(" ", "_")

    # Try exact match first
    if subtype_lower in TRANSPORT_FACTORS:
        factor = TRANSPORT_FACTORS[subtype_lower]
    else:
        # Try partial matches
        if "petrol" in subtype_lower or "gasoline" in subtype_lower:
            factor = TRANSPORT_FACTORS["car_petrol"]
        elif "diesel" in subtype_lower:
            factor = TRANSPORT_FACTORS["car_diesel"]
        elif "electric" in subtype_lower or "ev" in subtype_lower:
            factor = TRANSPORT_FACTORS["car_electric"]
        elif "hybrid" in subtype_lower:
            factor = TRANSPORT_FACTORS["car_hybrid"]
        elif "motorcycle" in subtype_lower or "bike" in subtype_lower:
            factor = TRANSPORT_FACTORS["motorcycle"]
        elif "scooter" in subtype_lower:
            factor = TRANSPORT_FACTORS["scooter"]
        elif "bus" in subtype_lower:
            factor = TRANSPORT_FACTORS["bus"]
        elif "train" in subtype_lower:
            factor = TRANSPORT_FACTORS["train"]
        elif "metro" in subtype_lower or "subway" in subtype_lower:
            factor = TRANSPORT_FACTORS["metro"]
        elif "flight" in subtype_lower or "airplane" in subtype_lower:
            if value > 1500:  # Assuming value is distance in km
                factor = TRANSPORT_FACTORS["flight_long"]
            else:
                factor = TRANSPORT_FACTORS["flight_short"]
        else:
            factor = TRANSPORT_FACTORS["default"]

    return Decimal(str(value)) * factor


def get_food_emission(subtype: str, value: float, unit: str = "day") -> Decimal:
    """Calculate CO2 emission for food activities."""
    subtype_lower = subtype.lower().replace("-", "_").replace(" ", "_")

    # Normalize to per-day factor
    if unit.lower() in FOOD_UNITS:
        days = value
    else:
        days = 1  # Assume daily average if unit not recognized

    # Find matching factor
    if subtype_lower in FOOD_FACTORS:
        factor = FOOD_FACTORS[subtype_lower]
    else:
        if "vegan" in subtype_lower:
            factor = FOOD_FACTORS["vegan"]
        elif "vegetarian" in subtype_lower:
            factor = FOOD_FACTORS["vegetarian"]
        elif "pescatarian" in subtype_lower or "fish" in subtype_lower:
            factor = FOOD_FACTORS["pescatarian"]
        elif "meat" in subtype_lower or "omnivore" in subtype_lower:
            factor = FOOD_FACTORS["omnivore"]
        elif "beef" in subtype_lower:
            factor = FOOD_FACTORS["beef"]
        elif "pork" in subtype_lower:
            factor = FOOD_FACTORS["pork"]
        elif "chicken" in subtype_lower or "poultry" in subtype_lower:
            factor = FOOD_FACTORS["chicken"]
        else:
            factor = FOOD_FACTORS["default"]

    return factor * Decimal(str(days))


def get_energy_emission(subtype: str, value: float, unit: str = "kWh") -> Decimal:
    """Calculate CO2 emission for energy activities."""
    subtype_lower = subtype.lower().replace("-", "_").replace(" ", "_")

    # Normalize to kWh
    if unit.lower() in ENERGY_UNITS:
        kwh = value
    else:
        kwh = value

    # Find matching factor
    if subtype_lower in ENERGY_FACTORS:
        factor = ENERGY_FACTORS[subtype_lower]
    else:
        if "electric" in subtype_lower or "grid" in subtype_lower:
            factor = ENERGY_FACTORS["electricity"]
        elif "gas" in subtype_lower or "natural" in subtype_lower:
            factor = ENERGY_FACTORS["natural_gas"]
        elif "lpg" in subtype_lower:
            factor = ENERGY_FACTORS["lpg"]
        elif "solar" in subtype_lower:
            factor = ENERGY_FACTORS["solar"]
        elif "wind" in subtype_lower:
            factor = ENERGY_FACTORS["wind"]
        elif "hydro" in subtype_lower or "hydroelectric" in subtype_lower:
            factor = ENERGY_FACTORS["hydro"]
        elif "renewable" in subtype_lower or "green" in subtype_lower:
            factor = ENERGY_FACTORS["renewable"]
        else:
            factor = ENERGY_FACTORS["default"]

    return factor * Decimal(str(kwh))


def calculate_carbon_emission(activity_type: str, subtype: str, value: float, unit: str = "") -> Tuple[Decimal, str]:
    """
    Calculate carbon emission based on activity type.

    Returns:
        Tuple of (emission in kg CO2, suggested_unit)
    """
    activity_type = activity_type.lower()

    if activity_type == "transport":
        emission = get_transport_emission(subtype, value)
        return emission, "kg CO2"
    elif activity_type == "food":
        emission = get_food_emission(subtype, value, unit)
        return emission, "kg CO2/day"
    elif activity_type == "energy":
        emission = get_energy_emission(subtype, value, unit)
        return emission, "kg CO2"
    else:
        return Decimal("0"), "kg CO2"


def get_recommendation(emission_type: str, current_value: float, total_daily: float) -> dict:
    """Generate a recommendation based on emission patterns."""
    recommendations = {
        "transport": [
            {
                "id": "transport_1",
                "title": "Use Public Transport",
                "description": "Switching from car to public transport can reduce your transport emissions by up to 50%.",
                "potential_savings": 0.5,
                "category": "transport",
                "action_items": [
                    "Check local bus/train routes",
                    "Consider a monthly pass",
                    "Plan routes to minimize walking"
                ]
            },
            {
                "id": "transport_2",
                "title": "Carpooling",
                "description": "Sharing rides with others can cut your commuting emissions in half.",
                "potential_savings": 0.4,
                "category": "transport",
                "action_items": [
                    "Find carpool partners at work",
                    "Use carpooling apps",
                    "Coordinate with neighbors"
                ]
            },
            {
                "id": "transport_3",
                "title": "Bike or Walk",
                "description": "For short distances, cycling or walking produces zero emissions.",
                "potential_savings": 0.3,
                "category": "transport",
                "action_items": [
                    "Plan bike-friendly routes",
                    "Invest in a good lock",
                    "Start with once a week"
                ]
            }
        ],
        "food": [
            {
                "id": "food_1",
                "title": "Reduce Meat Consumption",
                "description": "Cutting meat by half can significantly reduce your food-related carbon footprint.",
                "potential_savings": 0.3,
                "category": "food",
                "action_items": [
                    "Try Meatless Monday",
                    "Explore plant-based alternatives",
                    "Choose local produce"
                ]
            },
            {
                "id": "food_2",
                "title": "Eat Seasonal & Local",
                "description": "Locally sourced food reduces transportation emissions.",
                "potential_savings": 0.15,
                "category": "food",
                "action_items": [
                    "Visit farmers markets",
                    "Check origin labels",
                    "Preserve seasonal produce"
                ]
            },
            {
                "id": "food_3",
                "title": "Reduce Food Waste",
                "description": "Up to 30% of food is wasted. Planning meals can help.",
                "potential_savings": 0.2,
                "category": "food",
                "action_items": [
                    "Plan meals weekly",
                    "Use leftovers creatively",
                    "Compost organic waste"
                ]
            }
        ],
        "energy": [
            {
                "id": "energy_1",
                "title": "Switch to LED Bulbs",
                "description": "LED bulbs use 75% less energy than incandescent bulbs.",
                "potential_savings": 0.1,
                "category": "energy",
                "action_items": [
                    "Replace bulbs room by room",
                    "Choose correct brightness (lumens)",
                    "Look for energy star rating"
                ]
            },
            {
                "id": "energy_2",
                "title": "Unplug Idle Devices",
                "description": "Phantom energy can account for 10% of electricity use.",
                "potential_savings": 0.08,
                "category": "energy",
                "action_items": [
                    "Use power strips",
                    "Unplug chargers when not in use",
                    "Enable sleep mode on computers"
                ]
            },
            {
                "id": "energy_3",
                "title": "Optimize Thermostat",
                "description": "Reducing heating/cooling by 1°C can save 10% on energy bills.",
                "potential_savings": 0.15,
                "category": "energy",
                "action_items": [
                    "Set programmable thermostat",
                    "Wear appropriate clothing",
                    "Seal windows and doors"
                ]
            }
        ]
    }

    return recommendations.get(emission_type, [])
