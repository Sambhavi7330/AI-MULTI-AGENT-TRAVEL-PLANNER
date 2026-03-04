import os
import requests
import time


class AmadeusService:
    def __init__(self):
        self.client_id = os.getenv("AMADEUS_CLIENT_ID")
        self.client_secret = os.getenv("AMADEUS_CLIENT_SECRET")
        self.base_url = os.getenv("AMADEUS_BASE_URL", "https://test.api.amadeus.com")

        self.access_token = None
        self.token_expiry = 0

    # ==============================
    # 🔐 OAuth Token
    # ==============================
    def _get_token(self):

        if self.access_token and time.time() < self.token_expiry:
            return self.access_token

        url = f"{self.base_url}/v1/security/oauth2/token"

        data = {
            "grant_type": "client_credentials",
            "client_id": self.client_id,
            "client_secret": self.client_secret
        }

        response = requests.post(url, data=data)

        if response.status_code != 200:
            raise Exception(f"Amadeus Auth Failed: {response.text}")

        token_data = response.json()

        self.access_token = token_data["access_token"]
        self.token_expiry = time.time() + token_data["expires_in"] - 60

        return self.access_token

    # ==============================
    # 🏨 Hotel Search
    # ==============================
    def search_hotels(self, city_code, check_in, check_out):

        token = self._get_token()

        url = f"{self.base_url}/v2/shopping/hotel-offers"

        headers = {
            "Authorization": f"Bearer {token}"
        }

        params = {
            "cityCode": city_code,
            "checkInDate": check_in,
            "checkOutDate": check_out,
            "roomQuantity": 1,
            "adults": 2
        }

        response = requests.get(url, headers=headers, params=params)

        if response.status_code != 200:
            return {"error": response.text}

        return response.json()

    # ==============================
    # ✈ Flight Search
    # ==============================
    def search_flights(self, origin, destination, departure_date):

        token = self._get_token()

        url = f"{self.base_url}/v2/shopping/flight-offers"

        headers = {
            "Authorization": f"Bearer {token}"
        }

        params = {
            "originLocationCode": origin,
            "destinationLocationCode": destination,
            "departureDate": departure_date,
            "adults": 1,
            "currencyCode": "INR",
            "max": 5
        }

        response = requests.get(url, headers=headers, params=params)

        if response.status_code != 200:
            return {"error": response.text}

        return response.json()