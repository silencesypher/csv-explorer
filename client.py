# Run this in a second terminal while the Flask app is running.
import requests

data = requests.get("http://127.0.0.1:5000/api/shape").json()
print(data["rows"])
