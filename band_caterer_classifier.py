import database

# ✅ International Band Mapping
INTERNATIONAL_BAND_MAPPING = {
    7: ["IAD", "JFK", "LAX", "YYZ"],  # International Stations for Band 7
    6: ["CAN", "PKX", "ICN", "MNL"],  # International Stations for Band 6
    5: ["BKK", "KUL", "MRU", "CGK", "SIN", "LHR", "MAN", "CMN", "LGW", "BHX", "JNB"],  # International Stations for Band 5
    4: ["CDG", "FRA", "MXP", "MAD", "GVA", "VIE", "MUC", "FCO", "AMS", "BCN", "MLE", "ALG", "TUN", "KAN", "EBB", "DAR", "MIR", "SFA", "DJE", "GAE"],  # International Stations for Band 4
    3: ["DAC", "BOM", "BLR", "COK", "DEL", "HYD", "MAA", "LKO", "ISB", "LHE", "MUX", "PEW", "KHI", "IST", "ATH", "BEY", "DXB", "DOH", "MCT", "EBL", "IKA", "AUH", "HBE", "ADD", "NBO", "KRT", "CAI", "DIJ"],  # International Stations for Band 3
    2: ["HBE", "KRT", "KWI", "BAH", "DOH", "DXB", "AUH", "AMM"],  # International Stations for Band 2
}

DOMESTIC_BAND_MAPPING = [
    {"band": 2, "from": "RUH", "to": "JED"},  # Domestic Route Band 2
    {"band": 2, "from": "JED", "to": "RUH"},  # Domestic Route Band 2
    {"band": 2, "from": "AHB", "to": "MED"},  # Domestic Route Band 2
    {"band": 2, "from": "AHB", "to": "TUU"},  # Domestic Route Band 2
    {"band": 2, "from": "SHW", "to": "TIF"},  # Domestic Route Band 2
    {"band": 2, "from": "ABT", "to": "DMM"},  # Domestic Route Band 2
    {"band": 2, "from": "AHB", "to": "DMM"},  # Domestic Route Band 2
    {"band": 2, "from": "BHH", "to": "DMM"},  # Domestic Route Band 2
    {"band": 2, "from": "EAM", "to": "DMM"},  # Domestic Route Band 2
    {"band": 2, "from": "GIZ", "to": "DMM"},  # Domestic Route Band 2
    {"band": 2, "from": "HAS", "to": "DMM"},  # Domestic Route Band 2
    {"band": 2, "from": "MED", "to": "DMM"},  # Domestic Route Band 2
    {"band": 2, "from": "NUM", "to": "DMM"},  # Domestic Route Band 2
    {"band": 2, "from": "TIF", "to": "DMM"},  # Domestic Route Band 2
    {"band": 2, "from": "TUU", "to": "DMM"},  # Domestic Route Band 2
    {"band": 2, "from": "TUI", "to": "DMM"},  # Domestic Route Band 2
    {"band": 2, "from": "AQI", "to": "JED"},  # Domestic Route Band 2
    {"band": 2, "from": "AJF", "to": "JED"},  # Domestic Route Band 2
    {"band": 2, "from": "DMM", "to": "JED"},  # Domestic Route Band 2
    {"band": 2, "from": "EAM", "to": "JED"},  # Domestic Route Band 2
    {"band": 2, "from": "HOF", "to": "JED"},  # Domestic Route Band 2
    {"band": 2, "from": "NUM", "to": "JED"},  # Domestic Route Band 2
    {"band": 2, "from": "RAE", "to": "JED"},  # Domestic Route Band 2
    {"band": 2, "from": "RAH", "to": "JED"},  # Domestic Route Band 2
    {"band": 2, "from": "SHW", "to": "JED"},  # Domestic Route Band 2
    {"band": 2, "from": "SSH", "to": "JED"},  # Domestic Route Band 2
    {"band": 2, "from": "TUI", "to": "JED"},  # Domestic Route Band 2
    {"band": 2, "from": "TUU", "to": "JED"},  # Domestic Route Band 2
    {"band": 2, "from": "URY", "to": "JED"},  # Domestic Route Band 2
    {"band": 2, "from": "ABT", "to": "RUH"},  # Domestic Route Band 2
    {"band": 2, "from": "AHB", "to": "RUH"},  # Domestic Route Band 2
    {"band": 2, "from": "HBE", "to": "RUH"},  # Domestic Route Band 2
    {"band": 2, "from": "BHH", "to": "RUH"},  # Domestic Route Band 2
    {"band": 2, "from": "EAM", "to": "RUH"},  # Domestic Route Band 2
    {"band": 2, "from": "EJH", "to": "RUH"},  # Domestic Route Band 2
    {"band": 2, "from": "GIZ", "to": "RUH"},  # Domestic Route Band 2
    {"band": 2, "from": "MED", "to": "RUH"},  # Domestic Route Band 2
    {"band": 2, "from": "NUM", "to": "RUH"},  # Domestic Route Band 2
    {"band": 2, "from": "RAE", "to": "RUH"},  # Domestic Route Band 2
    {"band": 2, "from": "RAH", "to": "RUH"},  # Domestic Route Band 2
    {"band": 2, "from": "SHW", "to": "RUH"},  # Domestic Route Band 2
    {"band": 2, "from": "SSH", "to": "RUH"},  # Domestic Route Band 2
    {"band": 2, "from": "TIF", "to": "RUH"},  # Domestic Route Band 2
    {"band": 2, "from": "TUI", "to": "RUH"},  # Domestic Route Band 2
    {"band": 2, "from": "TUU", "to": "RUH"},  # Domestic Route Band 2
    {"band": 2, "from": "ULH", "to": "RUH"},  # Domestic Route Band 2
    {"band": 2, "from": "URY", "to": "RUH"},  # Domestic Route Band 2
    {"band": 2, "from": "YNB", "to": "RUH"},  # Domestic Route Band 2
    {"band": 2, "from": "ELQ", "to": "MED"},  # Domestic Route Band 2
    {"band": 2, "from": "ELQ", "to": "RUH"},  # Domestic Route Band 2
    {"band": 2, "from": "ELQ", "to": "JED"},  # Domestic Route Band 2
    {"band": 2, "from": "ELQ", "to": "DMM"},  # Domestic Route Band 2
    {"band": 1, "from": "AHB", "to": "TIF"},  # Domestic Route Band 1
    {"band": 1, "from": "GIZ", "to": "TIF"},  # Domestic Route Band 1
    {"band": 1, "from": "AHB", "to": "SHW"},  # Domestic Route Band 1
    {"band": 1, "from": "TUU", "to": "MED"},  # Domestic Route Band 1
    {"band": 1, "from": "AQI", "to": "RUH"},  # Domestic Route Band 1
    {"band": 1, "from": "DMM", "to": "RUH"},  # Domestic Route Band 1
    {"band": 1, "from": "DWD", "to": "RUH"},  # Domestic Route Band 1
    {"band": 1, "from": "HAS", "to": "RUH"},  # Domestic Route Band 1
    {"band": 1, "from": "HOF", "to": "RUH"},  # Domestic Route Band 1
    {"band": 1, "from": "WAE", "to": "RUH"},  # Domestic Route Band 1
    {"band": 1, "from": "ABT", "to": "JED"},  # Domestic Route Band 1
    {"band": 1, "from": "AHB", "to": "JED"},  # Domestic Route Band 1
    {"band": 1, "from": "BHH", "to": "JED"},  # Domestic Route Band 1
    {"band": 1, "from": "DWD", "to": "JED"},  # Domestic Route Band 1
    {"band": 1, "from": "EJH", "to": "JED"},  # Domestic Route Band 1
    {"band": 1, "from": "GIZ", "to": "JED"},  # Domestic Route Band 1
    {"band": 1, "from": "HAS", "to": "JED"},  # Domestic Route Band 1
    {"band": 1, "from": "MED", "to": "JED"},  # Domestic Route Band 1
    {"band": 1, "from": "TIF", "to": "JED"},  # Domestic Route Band 1
    {"band": 1, "from": "ULH", "to": "JED"},  # Domestic Route Band 1
    {"band": 1, "from": "WAE", "to": "JED"},  # Domestic Route Band 1
    {"band": 1, "from": "YNB", "to": "JED"},  # Domestic Route Band 1
]

CATERER_MAPPING = {
    "JFK": "121 INFLIGHT CATERING",
    "LHR": "NEWREST",
    "DEL": "TAJ SATS AIR CATERING LIMITED",
    "RUH": "CATRION",  # Default assignment
    "JED": "CATRION",  # Default assignment
    "MED": "CATRION",
    "DMM": "CATRION",
    "CAI": "CATRION",
    "MAD": "Newrest",
    "CDG": "Newrest",
    "MAN": "Newrest",
    "LGW": "Newrest",
    "GVA": "Newrest",
    "BHX": "Newrest",
    "FRA": "Newrest",
    "MUC": "Newrest",
    "AMS": "Newrest",
    "BCN": "Newrest",
    "MXP": "DO AND CO EUROPE",
    "FCO": "GATE GOURMET GMBH HOLDING DEUTCHLAND",
    "ZHR": "GATEGROUP",
    "IST": "TURKISH DO AND CO",
    "LAX": "HACOR INFLIGHT CATERING",
    "IAD": "LSG SKYCHEFS AMERICAS",
    "YYZ": "NEWREST AMERICA AND CANADA",
    "HYD": "Sky Gourmet Catering Pvt.Ltd",
    "BOM": "TAJ SATS AIR CATERING LIMITED",
    "BLR": "TAJ SATS AIR CATERING LIMITED",
    "MAA": "TAJ SATS AIR CATERING LIMITED",
    "COK": "LULU FLIGHT KITCHEN PVT LTD",
    "LKO": "Pradeep Air Catere",
    "KNO": "AEROFOOD ACS",
    "MNL": "MacroAsia Catering Services, Inc.",
    "KUL": "KLAS Catering",
    "SIN": "DNATA",
    "CGK": "PURANTARA INFLIGHT CATERING",
    "CAN": "Guangzhou Nanland Air Catering Co., Ltd",
    "PKX": "Guangzhou Nanland Air Catering Co., Ltd",
    "HKT": "Bangkok Air Catering Phuket",
    "BKK": "LSG Sky chefs",
    "MRU": "Beachcomber Catering",
    "CMN": "NEWREST",
    "JNB": "NEWREST",
}
# ✅ Default Caterer
DEFAULT_CATERER = "CATRION"

def classify_band_and_caterer(survey_id, departure_airport, arrival_airport, flight_type):
    """
    Classifies both Band and Caterer for a given flight and updates survey_mf.
    
    Parameters:
        - survey_id: The unique survey identifier.
        - departure_airport: The departure airport code.
        - arrival_airport: The arrival airport code.
        - flight_type: The type of flight (e.g., 'international', 'domestic').
    
    Returns:
        - A message indicating the result of the operation.
    """
    # Convert values to uppercase and trim spaces
    departure_airport = str(departure_airport).strip().upper()
    arrival_airport = str(arrival_airport).strip().upper()
    flight_type = str(flight_type).strip().lower()
    
    print(f"🟢 Checking Bands & Caterer for Survey {survey_id}: {departure_airport} → {arrival_airport} ({flight_type})")
    
    # Band Classification (International & Domestic)
    matched_band = None
    if flight_type == "international":
        matched_band = next(
            (band for band, stations in INTERNATIONAL_BAND_MAPPING.items()
             if departure_airport in stations or arrival_airport in stations),
            None
        )
    elif flight_type == "domestic":
        matched_band = next(
            (route["band"] for route in DOMESTIC_BAND_MAPPING
             if (departure_airport == route["from"] and arrival_airport == route["to"]) or
                (departure_airport == route["to"] and arrival_airport == route["from"])),
            None
        )
    
    # Assign Caterer (Based on Departure Airport)
    caterer_name = CATERER_MAPPING.get(departure_airport, DEFAULT_CATERER)
    print(f"🟢 Caterer Assigned: {caterer_name} for Departure Airport: {departure_airport}")
    
    # Update or insert into survey_mf
    database.update_or_insert_survey_mf(survey_id, matched_band, caterer_name)
    
    return f"✅ Processed Bands & Caterers for survey {survey_id}."