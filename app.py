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
    return df.describe().to_html()

@app.route("/column/<col>")
def show_column(col):
    if col not in df.columns:
        return "Column not found", 404
    return df[col].describe().to_frame().to_html()

@app.route("/row/<int:index>")
def show_row(index):
    if index < 0 or index >= len(df):
        return "Row not found", 404
    return df.iloc[index].to_frame().to_html()