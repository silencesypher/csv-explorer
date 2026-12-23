from flask import Flask
import pandas as pd

app = Flask(__name__)

df = pd.DataFrame({
    "name": ["Asha", "Ravi", "Meera", "Kabir"],
    "age": [21, 23, 22, 25],
    "score": [88, 74, 91, 67],
})

@app.route("/")
def home():
    return "CSV Explorer is running"

@app.route("/data")
def show_data():
    return df.to_html()

@app.route("/summary")
def show_summary():
    return df.agg(['mean', 'std']).to_html()