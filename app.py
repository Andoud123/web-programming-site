"""
Web Programming — Flask application (Week 4).

Download this file from e-learning and REPLACE all the contents of your existing
app.py with it. Then run your app as usual.

WHAT THIS FILE DOES (the "black box" for this week)
---------------------------------------------------
It adds the "Engineering Student Profile" form. You do NOT need to understand this
code yet — server-side form handling is taught in a later session. For now:

  GET  /submit-profile   -> shows your form   (you build templates/profile_form.html)
  POST /submit-profile   -> reads the submitted data and shows your profile page
                            (renders templates/profile.html, which extends your
                             base.html so it appears in YOUR design / CSS)

HOW THE DATA REACHES THE PROFILE PAGE
-------------------------------------
When the form is submitted, this route reads every field the form sends and hands
it to profile.html. Three variables are available inside profile.html:

  data      -> a dictionary of all single-value fields, keyed by the field `name`,
               e.g. data['fullname'], data['student_id'], data['email'],
               data['major'], data['gpa'], data['project_title'], ...
  skills    -> a LIST of the ticked "skills" checkboxes
  software  -> a LIST of the selected "software" options (from the multiple <select>)

Note: `skills` and `software` can hold several values, so they are read as lists.
Every other field is a single value inside `data`.

Example inside profile.html (which extends your base.html):

  <h1>{{ data['fullname'] }}</h1>
  <p>{{ data['major'] }}</p>
  <p>Skills: {{ skills | join(', ') }}</p>
  <p>Software: {{ software | join(', ') }}</p>
"""

from flask import Flask, render_template, request
from validators import validate_profile  # for profile-form-validated

app = Flask(__name__)

from quiz_api import init_quiz
init_quiz(app)


@app.route("/")
def home():
    """Serve the portfolio home page."""
    return render_template("index.html")


@app.route("/nocss-index")
def nocss_index():
    weekly_work = [
        {"week": 3, "title": "NO CSS - History of the Internet", "url": "/nocss-internet-history"},
        {"week": 3, "title": "NO CSS - History of the Web", "url": "/nocss-web-history"},
        {"week": 3, "title": "NO CSS - History of the Internet (AI)", "url": "/nocss-internet-history-ai"},
        {"week": 3, "title": "NO CSS - History of the Web (AI)", "url": "/nocss-web-history-ai"},

        {"week": 4, "title": "NO CSS - Engineering Profile Form", "url": "/nocss-profile-form"},

    ]

    return render_template("NO CSS/nocss-index.html", weekly_work=weekly_work)


@app.route("/internet-history")
def internet_history():
    return render_template("internet-history.html")


@app.route("/web-history")
def web_history():
    return render_template("web-history.html")


@app.route("/internet-history-ai")
def internet_history_ai():
    return render_template("internet-history-ai.html")


@app.route("/web-history-ai")
def web_history_ai():
    return render_template("web-history-ai.html")


@app.route("/nocss-internet-history")
def nocss_internet_history():
    return render_template("NO CSS/nocss-internet-history.html")


@app.route("/nocss-web-history")
def nocss_web_history():
    return render_template("NO CSS/nocss-web-history.html")


@app.route("/nocss-internet-history-ai")
def nocss_internet_history_ai():
    return render_template("NO CSS/nocss-internet-history-ai.html")


@app.route("/nocss-web-history-ai")
def nocss_web_history_ai():
    return render_template("NO CSS/nocss-web-history-ai.html")


@app.route("/nocss-profile-form")
def nocss_profile_form():
    return render_template("NO CSS/nocss-profile-form.html")


@app.route("/quiz")
def quiz():
    return render_template("quiz.html")


@app.route("/submit-profile", methods=["GET", "POST"])
def submit_profile():
    """
    GET  -> show the profile form (you build templates/profile_form.html).
    POST -> read the submitted fields and show the profile page
            (templates/profile.html, which extends your base.html).
    """
    if request.method == "POST":
        data = request.form.to_dict()                   # all single-value fields
        skills = request.form.getlist("skills")         # checkboxes -> list
        software = request.form.getlist("software")     # multiple <select> -> list
        return render_template(
            "profile.html", data=data, skills=skills, software=software
        )

    # First visit (GET): just show the empty form.
    return render_template("profile-form.html")

@app.route("/submit-profile-js", methods=["GET", "POST"])
def submit_profile_js():
    """
    GET  -> show the profile form (you build templates/profile_form.html).
    POST -> read the submitted fields and show the profile page
            (templates/profile.html, which extends your base.html).
    """
    if request.method == "POST":
        data = request.form.to_dict()                   # all single-value fields
        skills = request.form.getlist("skills")         # checkboxes -> list
        software = request.form.getlist("software")     # multiple <select> -> list
        return render_template(
            "profile.html", data=data, skills=skills, software=software
        )

    # First visit (GET): just show the empty form.
    return render_template("profile-form-js.html")


@app.route("/nocss-submit-profile", methods=["GET", "POST"])
def nocss_submit_profile():
    if request.method == "POST":
        data = request.form.to_dict()
        skills = request.form.getlist("skills")
        software = request.form.getlist("software")

        return render_template(
            "nocss-profile.html",
            data=data,
            skills=skills,
            software=software
        )

    return render_template("nocss-profile-form.html")

@app.route("/profile-validated", methods=["GET", "POST"])
def profile_validated():
  if request.method == "POST":
    errors, cleaned = validate_profile(request.form)
    if errors:
      # something's wrong -> re-show the FORM with errors + what was typed
      return render_template(
        "profile-form-validated.html",
        errors=errors,
        data=request.form,
        sel_skills=request.form.getlist("skills"),
        sel_software=request.form.getlist("software"),
      )
    # all good -> show the profile
    return render_template("profile.html", data=cleaned,
               skills=cleaned.get("skills", []),
               software=cleaned.get("software", []))
  # first visit (GET): empty form
  return render_template("profile-form-validated.html",
             errors={}, 
             data={}, 
             sel_skills=[], 
             sel_software=[])

if __name__ == "__main__":
    app.run(debug=True)