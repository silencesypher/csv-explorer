from flask import Flask, render_template
import pandas as pd

app = Flask(__name__)

df = pd.DataFrame({
    "name": ["Asha", "Ravi", "Meera", "Kabir"],
    "age": [21, 23, 22, 25],
    "score": [88, 74, 91, 67],
})

@app.route("/")
def home():
    return render_template("home.html", columns=df.columns)

@app.route("/data")
def show_data():
    return render_template("table.html", title="Data", table=df.to_html())

@app.route("/summary")
def show_summary():
    return render_template("table.html", title="Summary", table=df.describe().to_html())

@app.route("/column/<col>")
def show_column(col):
    if col not in df.columns:
        return "Column not found", 404
    table = df[col].describe().to_frame().to_html()
    return render_template("table.html", title=f"Column: {col}", table=table)

@app.route("/row/<int:index>")
def show_row(index):
    if index < 0 or index >= len(df):
        return "Row not found", 404
    table = df.iloc[index].to_frame().to_html()
    return render_template("table.html", title=f"Row {index}", table=table)

@app.route("/api/shape")
def api_shape():
    rows, columns = df.shape
    return {"rows": rows, "columns": columns}

@app.route("/api/summary")
def api_summary():
    return df.describe().to_dict()
