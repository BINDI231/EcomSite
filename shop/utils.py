import requests
import cloudinary.uploader
from django.conf import settings

GOOGLE_API_KEY = settings.GOOGLE_API_KEY
GOOGLE_CX = settings.GOOGLE_CX


def fetch_best_google_image(query):
    search_url = "https://www.googleapis.com/customsearch/v1"

    params = {
        "q": query,
        "cx": GOOGLE_CX,
        "key": GOOGLE_API_KEY,
        "searchType": "image",
        "num": 3,
        "imgSize": "large"
    }

    try:
        response = requests.get(search_url, params=params)
        data = response.json()

        if "items" not in data:
            return None, None, None  # MUST RETURN 3 VALUES

        best_img = data["items"][0]
        google_url = best_img["link"]

        upload = cloudinary.uploader.upload(
            google_url,
            folder=f"products/{query}"
        )

        public_id = upload["public_id"]
        secure_url = upload["secure_url"]

        return public_id, secure_url, google_url

    except Exception as e:
        print("GOOGLE/Cloudinary Error:", e)
        return None, None, None  # MUST RETURN 3 VALUES
    
import random
def generate_invoice_number():
    return f"INV{random.randint(100000, 999999)}"

