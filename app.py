from flask import Flask, request, redirect
import json
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

FILE = "issues.json"
UPLOAD_FOLDER = "uploads"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def load_data():
    if not os.path.exists(FILE):
        return {"complaints": []}

    with open(FILE, "r") as f:
        data = json.load(f)

    if isinstance(data, list):
        return {"complaints": data}

    if isinstance(data, dict):
        data.setdefault("complaints", [])
        return data

    return {"complaints": []}


def save_data(data):
    with open(FILE, "w") as f:
        json.dump(data, f, indent=4)

@app.route("/")
def home():
    return """
    <html>
    <head>
    <title>FixNear</title>
    <style>
    body {
        background: #e8f5e9;
        font-family: Arial;
        text-align: center;
        padding: 20px;
    }
    .box {
        background: white;
        padding: 25px;
        border-radius: 15px;
        max-width: 400px;
        margin: auto;
    }
    input, select, textarea {
        width: 90%;
        padding: 10px;
        margin: 8px;
    }
    button {
        background: green;
        color: white;
        padding: 12px 25px;
        border: none;
        border-radius: 8px;
    }
    </style>
    </head>
    <body>
    <div class="box">
    <h1 style="color:green;">FixNear</h1>
    <h3>Report Local Problems</h3>

    <form action="/report" method="post"
    enctype="multipart/form-data">

    <select name="problem" required>
    <option value="">Select Problem</option>
    <option>Road Damage</option>
    <option>Water Leakage</option>
    <option>Garbage Problem</option>
    <option>Street Light Problem</option>
    <option>Drainage Problem</option>
    <option>Other</option>
    </select>

    <input name="location"
    placeholder="Enter Location" required>

    <textarea name="description"
    placeholder="Describe Problem" required></textarea>

    <p>Upload Problem Photo</p>
    <input type="file" name="photo" accept="image/*">

    <br><br>
    <button type="submit">Submit Complaint</button>
    </form>

    </div>
    </body>
    </html>
    """


@app.route("/report", methods=["POST"])
def report():
    data = load_data()

    # Accept both Raw JSON and HTML form data
    if request.is_json:
        form_data = request.get_json() or {}
    else:
        form_data = request.form

    complaint_id = "FIX" + str(
        len(data["complaints"]) + 1001
    )

    photo = request.files.get("photo")
    photo_name = ""

    if photo and photo.filename:
        photo_name = secure_filename(photo.filename)
        photo.save(os.path.join(UPLOAD_FOLDER, photo_name))

    complaint = {
        "id": complaint_id,
        "problem": form_data.get("problem", ""),
        "location": form_data.get("location", ""),
        "description": form_data.get("description", ""),
        "photo": photo_name,
        "status": "Submitted"
    }

    data["complaints"].append(complaint)
    save_data(data)

    return f"""
<html>
<body style="text-align:center;background:#e8f5e9;font-family:Arial;padding:30px;">

<h1 style="color:green;">Complaint Submitted Successfully!</h1>

<h2>Your Tracker ID: {complaint_id}</h2>

<p>Please save your Tracker ID.</p>

<a href="/complaints">
<button>Next</button>
</a>

</body>
</html>
"""



@app.route("/complaints")
def complaints():
    data = load_data()

    result = """
    <html>
    <body style="font-family:Arial;background:#e8f5e9;padding:20px;">
    <h1>Reported Problems</h1>
    """

    for item in data["complaints"]:
        result += f"""
        <div style="background:white;padding:15px;margin:12px;border-radius:12px;">
        <h3>{item.get('problem', 'Problem not specified')}</h3>
        <p>Complaint ID: {item['id']}</p>
        <p>Location: {item['location']}</p>
        <p>Description: {item['description']}</p>
        <p>Status: {item['status']}</p>
        """

        if item.get("photo"):
            result += f"""
            <img src="/uploads/{item['photo']}" width="200">
            """

        result += "</div>"

    result += """
    <a href="/track">
<button>Next - Track Complaint</button>
</a>
    </body>
    </html>
    """

    return result


    result += "</div>"

    result += """
    <br><br>
    <a href="/">Back Home</a>
    <br><br>
    <a href="/admin">Admin Dashboard</a>
    </body>
    </html>
    """
    return result


@app.route("/uploads/<filename>")
def uploaded_file(filename):
    from flask import send_from_directory
    return send_from_directory(UPLOAD_FOLDER, filename)
@app.route("/track", methods=["GET", "POST"])
def track():

    result = ""

    if request.method == "POST":

        cid = request.form["complaint_id"]
        data = load_data()

        for item in data["complaints"]:

            if item["id"] == cid:

                status = item["status"]

                stages = ["Submitted", "Working", "Resolved"]

                if status == "Submitted":
                    active = 1
                elif status == "Working":
                    active = 2
                else:
                    active = 3

                result = "<h2>Complaint Tracker</h2>"
                result += "<div style='display:flex;align-items:center;justify-content:center;'>"

                for i, stage in enumerate(stages):

                    color = "green" if i < active else "gray"

                    result += f"""
                    <div style="background:{color};
                    color:white;padding:12px;
                    border-radius:8px;margin:5px;">
                    {stage}
                    </div>
                    """

                    if i < 2:
                        result += "<div style='width:25px;height:5px;background:gray;'></div>"

                result += f"</div><h3>Current Status: {status}</h3>"

                break

        if result == "":
            result = "<h3>Complaint ID Not Found</h3>"

    return f"""
    <html>
    <body style="text-align:center;
    background:#e8f5e9;font-family:Arial;padding:30px;">

    <h1 style="color:green;">FixNear Tracker</h1>

    <form method="POST">
    <input name="complaint_id"
    placeholder="Enter Complaint ID" required>

    <button type="submit">Track Complaint</button>
    </form>

    {result}

    <br><br>
    <a href="/">Back Home</a>

    </body>
    </html>
    """
@app.route("/admin", methods=["GET", "POST"])
def admin():

    data = load_data()

    if request.method == "POST":

        cid = request.form["complaint_id"]
        new_status = request.form["status"]

        for c in data["complaints"]:
            if c["id"] == cid:
                c["status"] = new_status
                break

        save_data(data)

        return redirect("/admin")

    complaints = data["complaints"]

    total = len(complaints)

    pending = sum(
        1 for c in complaints
        if c["status"] == "Submitted"
    )

    resolved = sum(
        1 for c in complaints
        if c["status"] == "Resolved"
    )

    result = ""

    for c in complaints:

        result += f"""
        <div style="background:white;padding:15px;
        margin:10px;border-radius:10px;">

        <h3>{c['problem']}</h3>
        <p>ID: {c['id']}</p>
        <p>Location: {c['location']}</p>
        <p>Status: {c['status']}</p>

        <form method="POST">

        <input type="hidden"
        name="complaint_id"
        value="{c['id']}">

        <select name="status">
            <option>Submitted</option>
            <option>Working</option>
            <option>Resolved</option>
        </select>

        <button type="submit">
        Update Status
        </button>

        </form>
        </div>
        """

    return f"""
    <html>
    <body style="background:#e8f5e9;
    font-family:Arial;padding:20px;">

    <h1>FixNear Municipality Dashboard</h1>

    <h2>Total: {total}</h2>
    <h2>Pending: {pending}</h2>
    <h2>Resolved: {resolved}</h2>

    {result}

    <a href="/">Back Home</a>

    </body>
    </html>
    """
@app.route("/municipality", methods=["GET", "POST"])
def municipality():

    data = load_data()

    if request.method == "POST":

        cid = request.form["complaint_id"]
        status = request.form["status"]

        for c in data["complaints"]:
            if c["id"] == cid:
                c["status"] = status
                break

        save_data(data)

        return redirect("/municipality")

    result = ""

    for c in data["complaints"]:

        result += f"""
        <div style="background:white;padding:15px;
        margin:15px;border-radius:10px;">

        <h3>{c['problem']}</h3>
        <p>Complaint ID: {c['id']}</p>
        <p>Location: {c['location']}</p>
        <p>Description: {c['description']}</p>
        <p>Current Status: {c['status']}</p>

        <form method="POST">

        <input type="hidden"
        name="complaint_id" value="{c['id']}">

        <select name="status">
            <option>Submitted</option>
            <option>Working</option>
            <option>Resolved</option>
        </select>

        <button type="submit">Update Status</button>

        </form>
        </div>
        """

    return f"""
    <html>
    <body style="background:#e8f5e9;
    font-family:Arial;padding:20px;">

    <h1>Municipality Dashboard</h1>

    {result}

    <a href="/admin">Admin Dashboard</a>
    <br><br>
    <a href="/track">Complaint Tracker</a>
    <br><br>
<a href="/municipality">Municipality Dashboard</a>
<br><br>
<a href="/complaints">View All Complaints</a>
    <br><br>
    <a href="/">Home</a>

    </body>
    </html>
    """

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
