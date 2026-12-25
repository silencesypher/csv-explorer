import os
import uuid
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, send_file, session, url_for
import pandas as pd

import charts

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # reject uploads over 10 MB
# Signs the session cookie. "dev" is fine on your own computer, but never online.
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev")

UPLOAD_FOLDER = Path(app.root_path) / "uploads"
UPLOAD_FOLDER.mkdir(exist_ok=True)

SAMPLE_DF = pd.DataFrame({
    "name": ["Asha", "Ravi", "Meera", "Kabir"],
    "age": [21, 23, 22, 25],
    "score": [88, 74, 91, 67],
})

def load_df():
    """Return the current visitor's data, or the sample data if they have no file."""
    if "file_id" not in session:
        return SAMPLE_DF

    path = UPLOAD_FOLDER / session["file_id"]
    if not path.exists():
        session.clear()
        flash("Your file is no longer available, so you're seeing the sample data.")
        return SAMPLE_DF
    return pd.read_csv(path)

@app.route("/")
def home():
    df = load_df()
    return render_template("home.html", columns=df.columns)

@app.route("/upload", methods=["GET", "POST"])
def upload():
    # GET: the user is just opening the page
    if request.method == "GET":
        return render_template("upload.html")

    # POST: the user has submitted the form
    file = request.files.get("file")
    if file is None or file.filename == "":
        return render_template("upload.html", error="Please choose a file."), 400
    if not file.filename.lower().endswith(".csv"):
        return render_template("upload.html", error="Only .csv files are allowed."), 400

    try:
        new_df = pd.read_csv(file)
    except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError):
        return render_template("upload.html", error="That file could not be read as a CSV."), 400
    if new_df.empty:
        return render_template("upload.html", error="That CSV has no rows."), 400

    # Reading moved us to the end of the file, so go back to the start before saving
    # A random name stops two visitors' files from overwriting each other
    file_id = f"{uuid.uuid4().hex}.csv"
    file.seek(0)
    file.save(UPLOAD_FOLDER / file_id)

    # Remember this visitor's file in their session
    session["file_id"] = file_id
    session["file_name"] = file.filename
    flash(f"Uploaded {file.filename} ({len(new_df)} rows).")
    return redirect(url_for("show_data"))

@app.route("/reset", methods=["POST"])
def reset():
    session.clear()
    flash("Switched back to the sample data.")
    return redirect(url_for("home"))

@app.route("/data")
def show_data():
    df = load_df()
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
    df = load_df()
    return render_template("table.html", title="Summary", table=df.describe().to_html())

@app.route("/column/<path:col>")
def show_column(col):
    df = load_df()
    if col not in df.columns:
        return "Column not found", 404
    table = df[col].describe().to_frame().to_html()
    return render_template("column.html", col=col, table=table, has_chart=charts.can_chart(df[col]))

@app.route("/chart/<path:col>")
def column_chart(col):
    df = load_df()
    if col not in df.columns or not charts.can_chart(df[col]):
        return "Chart not found", 404
    return send_file(charts.draw_column(df[col]), mimetype="image/png")

@app.route("/row/<int:index>")
def show_row(index):
    df = load_df()
    if index < 0 or index >= len(df):
        return "Row not found", 404
    table = df.iloc[index].to_frame().to_html()
    return render_template("table.html", title=f"Row {index}", table=table)

@app.route("/api/shape")
def api_shape():
    df = load_df()
    rows, columns = df.shape
    return {"rows": rows, "columns": columns}

@app.route("/api/summary")
def api_summary():
    df = load_df()
    return df.describe().to_dict()
