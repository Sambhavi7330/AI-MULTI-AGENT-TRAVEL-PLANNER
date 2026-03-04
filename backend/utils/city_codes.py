CITY_IATA_CODES = {
    "Hyderabad": "HYD",
    "Goa": "GOI",
    "Mumbai": "BOM",
    "Bangalore": "BLR",
    "Chennai": "MAA",
    "Delhi": "DEL",
    "Hampi": "BLR",
    "Varanasi": "VNS"
}


def get_city_code(destination: str):
    return CITY_IATA_CODES.get(destination, "HYD")