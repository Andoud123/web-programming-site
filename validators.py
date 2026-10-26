import re          # Python's built-in Regular Expressions (regex) module
from datetime import date

# ---- patterns (compiled once) ------------------------------------
STUDENT_ID = re.compile(r"^\d{9}$")
FULLNAME = re.compile(r"^[A-Za-z][A-Za-z .'\-]{1,79}$")
EMAIL = re.compile(r"^[a-z.\-]+@net\.usek\.edu\.lb$")
PHONE = re.compile(r"^\+961 ?[0-9]{2} ?[0-9]{6}$")
GITHUB = re.compile(r"^https://github\.com/[A-Za-z0-9_-]+/?$")
HTTPS_URL = re.compile(r"^https://\S+$")
MONTH = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
TIME = re.compile(r"^(?:[01]\d|2[0-3]):[0-5]\d$")
HEXCOLOR = re.compile(r"^#[0-9A-Fa-f]{6}$")


# ---- allow-lists ------------------------------
MAJORS = {"Computer Engineering", "Electrical Engineering", "Biomedical Engineering", "Telecommunications Engineering"}
GRADUATION = {"Spring", "Summer", "Fall"}
YESNO = {"yes", "no"}
SKILLS = {"Programming", "Embedded Systems", "Electronics", "Computer Networks", "Telecommunications", "Biomedical Instrumentation", "Artificial Intelligence / Machine Learning", "Signal Processing"}
SOFTWARE = {"MATLab", "Simulink", "LabVIEW", "LTspice", "Vivado", "SolidWorks"}
PROJECT_AREAS = {"Artificial Intelligence", "Web Applications", "Cybersecurity", "Internet of Things", "Power Systems", "Renewable Energy", "Control Systems", "Medical Imaging", "Biosensors", "Medical Devices", "Wireless Communications", "5G / 6G Networks"}
REQUIRED = {"student_id", "fullname", "email", "phone", "birthdate", "portfolio", "gin446", "major", "gpa", "cred_nb", "internship_completed", "language", "software", "confirmation"}


def parse_date(text):
    try:
        return date.fromisoformat(text)
        # ISO YYY-MM-DD  
    except ValueError:
        return None

def to_number(text):
    try:
       return float(text)
    except ValueError:
       return None

def to_int(value):
    try:
        return int(value)
    except (ValueError, TypeError):
        return None


def validate_profile(form):
    errors = {}   # field name -> error message
    cleaned = {}   # field name -> trusted value
    
    # ---1. Required fields: must be present and not blank -----------
    for field in REQUIRED:
        if form.get(field, "").strip() == "":
            errors[field] = "This field is required."
    
    # ---2. Student ID: exactly 9 digits
    student_id = form.get("student_id", "").strip()
    if student_id != "" and not STUDENT_ID.match(student_id):
        errors["student_id"] = "Student ID must be exactly 9 digits."
    cleaned["student_id"] = student_id
    
    # ---3. Full name: letters, spaces, hyphens, apostrophes,2 to 80 chars
    fullname = form.get("fullname", "").strip()
    if fullname != "" and not FULLNAME.match(fullname):
        errors["fullname"] = "Use letters, spaces, hyphens or apostrophes (2-80 chars)."
    cleaned["fullname"] = fullname

    # ---4. USEK email (we also lower-case it so it is stored consistently)
    email = form.get("email", "").strip()
    if email != "" and not EMAIL.match(email):
        errors["email"] = "Use your USEK email (...@net.usek.edu.lb)."
    cleaned["email"] = email

    # ---5. Lebanese phone number
    phone = form.get("phone", "").strip()
    if phone != "" and not PHONE.match(phone):
        errors["phone"] = "Enter a valid Lebanese number, e.g. +961 70 123456."
    cleaned["phone"] = phone

    # ---6. Date of birth: a real date, not in the future, with a believable age
    birthdate = form.get("birthdate", "").strip()
    if birthdate != "":
        day = parse_date(birthdate)
        if day is None:
            errors["birthdate"] = "Not a valid date."
        elif day > date.today():
            errors["birthdate"] = "Date of birth cannot be in the future."
        else:
            age = (date.today() - day).days // 365
            if age < 15 or age > 100:
                errors["birthdate"] = "Age looks out of range."
    cleaned["birthdate"] = birthdate
    
    # ---7. GitHub link
    portfolio = form.get("portfolio", "").strip()
    if portfolio != "" and not GITHUB.match(portfolio):
        errors["portfolio"] = "Use a GitHub URL: https://github.com/username"
    cleaned["portfolio"] = portfolio

    # ---8. GIN446 site link (any https:// link)
    gin446 = form.get("gin446", "").strip()
    if gin446 != "" and not HTTPS_URL.match(gin446):
        errors["gin446"] = "Enter a valid https:// link."
    cleaned["gin446"] = gin446

    
    # ---9. Major: must be one of the allowed majors
    major = form.get("major", "").strip().lower()
    if major == "" and major not in MAJORS:
        errors["major"] = "Choose a valid major."
    cleaned["major"] = major
    
    # ---10. GPA: a number between 40 and 100
    gpa = form.get("gpa", "").strip()
    if gpa != "":
        number = to_number(gpa)
        if number is None or number < 40 or number > 100:
            errors["gpa"] = "GPA must be a number between 40 and 100."
    cleaned["gpa"] = gpa
    
    # ---11. Credits: a whole number between 0 and 148
    cred_nb = form.get("cred_nb", "").strip()
    if cred_nb != "":
        nb = to_number(cred_nb)
        if nb is None or nb < 0 or nb > 148:
            errors["cred_nb"] = "Credits must be a whole number between 0 and 148."
    cleaned["cred_nb"] = cred_nb

    # ---12. Expected graduation: spring / summer / fall
    graduation = form.get("graduation", "").strip()
    if graduation == "" or graduation not in GRADUATION:
        errors["graduation"] = "Choose Spring, Summer or Fall."
    cleaned["graduation"] = graduation

    # ---13. Graduation month: shape YYYY-MM
    grad = form.get("grad", "").strip()
    if grad != "" and not MONTH.match(grad):
        errors["grad"] = "Use the month picker (YYYY-MM)."
    cleaned["grad"] = grad

    #---14. Internship completed: yes / no
    internship_completed = form.get("internship_completed", "")
    if internship_completed == "" or internship_completed not in YESNO:
        errors["internship_completed"] = "Choose yes or no."
    cleaned["internship_completed"] = internship_completed

    #---15. Primary language: free text, but keep it short
    language = form.get("language", "").strip()
    if language == "":
        errors["language"] = "Precise what language do you use ?"
    elif len(language) > 40:
        errors["language"] = "Keep it under 40 characters."
    cleaned["language"] = language

    #---16. Skills: checkboxes -> a list. Keep only values we recognise.
    skills = form.getlist("skills")
    good_skills = []
    bad_skills = []
    for skill in skills:
        if skill in SKILLS:
            good_skills.append(skill)
        else:
            bad_skills.append(skill)
    if bad_skills:
        errors["skills"] = "Unknown skill(s): " + ", ".join(bad_skills)
    cleaned["skills"] = good_skills
    
    #---17. Software: multi-select -> a list. Same idea as skills.
    software = form.getlist("software")
    good_software = []
    bad_software = []
    for softwares in software:
        if softwares in SOFTWARE:
            good_software.append(softwares)
        else:
            bad_software.append(softwares)
    if bad_software:
        errors["software"] = "Unknown software: " + ", ".join(bad_software)
    cleaned["software"] = good_software

    #---18. Project title: at most 120 characters
    project_title = form.get("project_title", "").strip()
    if len(project_title) > 120:
        errors["project_title"] = "Title must be 120 characters or fewer."
    cleaned["project_title"] = project_title

    #---19. Project area: must be one of the allowed areas
    project_area = form.get("project_area", "").strip()
    if project_area != "" and project_area not in PROJECT_AREAS:
        errors["project_area"] = "Choose a valid project area."
    cleaned["project_area"] = project_area

    #---20. Description: at most 1000 characters
    description = form.get("description", "").strip()
    if len(description) > 1000:
        errors["description"] = "Description must be 1000 characters or fewer."
    cleaned["description"] = description

    #---21. Team size: a whole number from 1 to 4
    team_size = form.get("team_size", "").strip()
    if team_size != "":
        number = to_int(team_size)
        if number is None or number < 1 or number > 4:
            errors["team_size"] = "Team size must be a whole number from 1 to 4."
    cleaned["team_size"] = team_size

    #---22. Dashboard color: a hex colour like #c5a968 (default if left empty)
    project_color = form.get("project_color", "").strip()
    if project_color != "" and not HEXCOLOR.match(project_color):
        errors["project_color"] = "Use a colour like #c5a968."
    if project_color == "":
        project_color = "#c5a968"
    cleaned["project_color"] = project_color

    #---23. Meeting date: a real date
    meeting_date = form.get("meeting_date", "").strip()
    if meeting_date != "":
        meeting_day = parse_date(meeting_date)
        if meeting_day is None:
            errors["meeting_date"] = "Not a valid date."
        elif meeting_day < date.today():
            errors["meeting_date"] = "Meeting date cannot be before current day."
    cleaned["meeting_date"] = meeting_date

    #---24. Meeting time: shape HH:MM, between 08:00 and 18:00
    meeting_time = form.get("meeting_time", "").strip()
    if meeting_time != "":
        if not TIME.match(meeting_time):
            errors["meeting_time"] = "Use HH:MM."
        elif not ("08:00" <= meeting_time <= "18:00"):
            errors["meeting_time"] = "Pick a time between 08:00 and 18:00."
    cleaned["meeting_time"] = meeting_time

    #---25. Confirmation
    confirmation = form.get("confirmation", "")
    if confirmation != "Yes":
        errors["confirmation"] = "You must confirm the information is accurate."
    cleaned["confirmation"] = confirmation

    # Done: hand back the problems and the trusted values.
    return errors, cleaned