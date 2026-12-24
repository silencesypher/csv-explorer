from flask import Flask, render_template, request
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
    # Read the options from the URL, e.g. /data?sort=age&order=desc&rows=2
    column = request.args.get("column", df.columns[0])
    q = request.args.get("q", "").strip()
    sort = request.args.get("sort", "")
    order = request.args.get("order", "asc")
    rows = request.args.get("rows", type=int)

    # Anyone can type anything in a URL, so check column names before using them
    if column not in df.columns or (sort and sort not in df.columns):
        return "Unknown column", 400

    result = df
    if q:
        matches = result[column].astype(str).str.contains(q, case=False, regex=False, na=False)
        result = result[matches]
    if sort:
        result = result.sort_values(sort, ascending=(order != "desc"))
    if rows and rows > 0:
        result = result.head(rows)

    return render_template(
        "data.html",
        table=result.to_html(),
        columns=df.columns,
        column=column,
        q=q,
        sort=sort,
        order=order,
        rows=rows,
        shown=len(result),
        total=len(df),
    )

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
