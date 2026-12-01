#!/usr/bin/env python3
"""Builds guide.html — the client-facing Survey / Feedback user guide.

Each page is a fixed US Letter sheet (8.5in x 11in). Pages are listed in
PAGES in order; page numbers, running headers, footers and the contents page
are generated from that list. Render with render.swift.
"""
import html, os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "guide.html")

# ── helpers ──────────────────────────────────────────────────────────────
def b(t):  # bold UI label
    return f"<b>{t}</b>"

def p(t, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f"<p{c}>{t}</p>"

def h2(t, anchor=None):
    a = f' id="{anchor}"' if anchor else ""
    return f"<h2{a}>{t}</h2>"

def h3(t):
    return f"<h3>{t}</h3>"

def ul(items, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f"<ul{c}>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"

def steps(items):
    out = ['<div class="steps">']
    for n, (title, body) in enumerate(items, 1):
        out.append(f'<div class="step"><div class="num">{n}.</div><div class="sbody">'
                   f'<div class="stitle">{title}</div><div class="stext">{body}</div></div></div>')
    out.append("</div>")
    return "".join(out)

def callout(kind, body, title=None):
    t = title or kind.upper()
    return f'<div class="callout {kind}"><div class="ctitle">{t}</div><div class="cbody">{body}</div></div>'

def table(head, rows, widths=None, cls=""):
    cols = ""
    if widths:
        cols = "<colgroup>" + "".join(f'<col style="width:{w}">' for w in widths) + "</colgroup>"
    th = "".join(f"<th>{h}</th>" for h in head)
    trs = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<table class="{cls}">{cols}<thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>'

def path(*parts):
    return '<span class="path">' + ' <span class="arr">→</span> '.join(parts) + "</span>"

def stage_banner(kicker, title, path_html, intro, label="SIS path"):
    return (f'<div class="opener"><div class="kicker">{kicker}</div><h1>{title}</h1>'
            f'<div class="bpath"><span class="bl">{label}</span>{path_html}</div></div>'
            f'<p class="lead">{intro}</p>')

# ── flowchart (SVG) ──────────────────────────────────────────────────────
def flowchart():
    W, H = 708, 838
    lanes = [("SCHOOL ADMIN", "Sets up and schedules the survey", 0),
             ("STUDENT", "Answers from their own SIS account", 236),
             ("SUPERVISOR / ADMIN", "Monitors, follows up and reports", 472)]
    LW = 236
    s = [f'<svg class="flow" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">',
         '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
         '<path d="M0,0 L10,5 L0,10 z" fill="#1f2a2c"/></marker>'
         '<marker id="ahd" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
         '<path d="M0,0 L10,5 L0,10 z" fill="#0f5e59"/></marker></defs>']
    # lanes
    for i, (name, sub, x) in enumerate(lanes):
        fill = "#f7f8f8" if i % 2 == 0 else "#ffffff"
        s.append(f'<rect x="{x}" y="0" width="{LW}" height="{H}" fill="{fill}" stroke="#c9cfd0" stroke-width="0.8"/>')
        s.append(f'<rect x="{x}" y="0" width="{LW}" height="44" fill="#e9eded" stroke="#c9cfd0" stroke-width="0.8"/>')
        s.append(f'<text x="{x+LW/2}" y="20" class="lane">{name}</text>')
        s.append(f'<text x="{x+LW/2}" y="35" class="lanesub">{sub}</text>')

    def box(cx, y, title, sub=None, kind="proc", stage=None, w=198, h=50):
        x = cx - w/2
        if kind == "proc":
            s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#ffffff" stroke="#1f2a2c" stroke-width="1"/>')
        elif kind == "opt":
            s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#ffffff" stroke="#1f2a2c" stroke-width="1" stroke-dasharray="4 3"/>')
        elif kind == "pill":
            s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}" fill="#0f5e59"/>')
        elif kind == "event":
            s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#eef1f1" stroke="#8d9698" stroke-width="1"/>')
        tc = "pilltext" if kind == "pill" else "boxt"
        if stage:
            s.append(f'<rect x="{x}" y="{y}" width="30" height="{h}" fill="#1f2a2c"/>'
                     f'<text x="{x+15}" y="{y+h/2+4}" class="stg">{stage}</text>')
            tx = cx + 15
        else:
            tx = cx
        if sub:
            s.append(f'<text x="{tx}" y="{y+h/2-3}" class="{tc}">{title}</text>')
            sc = "pillsub" if kind == "pill" else "boxs"
            s.append(f'<text x="{tx}" y="{y+h/2+11}" class="{sc}">{sub}</text>')
        else:
            s.append(f'<text x="{tx}" y="{y+h/2+4}" class="{tc}">{title}</text>')
        return (cx, y, w, h)

    def diamond(cx, cy, text, text2=None, w=150, h=64):
        pts = f"{cx},{cy-h/2} {cx+w/2},{cy} {cx},{cy+h/2} {cx-w/2},{cy}"
        s.append(f'<polygon points="{pts}" fill="#ffffff" stroke="#1f2a2c" stroke-width="1"/>')
        if text2:
            s.append(f'<text x="{cx}" y="{cy-2}" class="dt">{text}</text><text x="{cx}" y="{cy+11}" class="dt">{text2}</text>')
        else:
            s.append(f'<text x="{cx}" y="{cy+4}" class="dt">{text}</text>')

    def line(pts, dashed=False, label=None, lx=None, ly=None, anchor="middle"):
        d = "M" + " L".join(f"{x},{y}" for x, y in pts)
        if dashed:
            s.append(f'<path d="{d}" fill="none" stroke="#0f5e59" stroke-width="1.1" stroke-dasharray="4 3" marker-end="url(#ahd)"/>')
        else:
            s.append(f'<path d="{d}" fill="none" stroke="#1f2a2c" stroke-width="1.1" marker-end="url(#ah)"/>')
        if label:
            s.append(f'<text x="{lx}" y="{ly}" class="lbl" text-anchor="{anchor}">{label}</text>')

    A, S, M = 118, 354, 590
    # ── admin lane
    box(A, 62, "START", "New survey needed", kind="pill", w=150, h=40)
    line([(A, 102), (A, 118)])
    box(A, 120, "Create Feedback Type", "Name + Feedback Mode", stage="1")
    line([(A, 170), (A, 186)])
    box(A, 188, "Write the questions", "Answers + Values · Sequence No.", stage="2")
    line([(A, 238), (78, 238), (78, 252)])
    diamond(78, 286, "Course Teacher", "+ Linear Scale?", w=128, h=64)
    line([(142, 286), (176, 286), (176, 316)], label="Yes", lx=150, ly=280, anchor="start")
    box(176, 318, "Tick NPS +", "set the buckets", kind="opt", w=104, h=38)
    line([(78, 318), (78, 393)], label="No", lx=72, ly=360, anchor="end")
    line([(176, 356), (176, 393)])
    box(A, 395, "Map questions", "Type + Semester · tick the full set", stage="3")
    line([(A, 445), (A, 461)])
    box(A, 463, "Schedule Feedback Activity", "Window · scope · notifications", stage="4")
    line([(A, 513), (A, 529)])
    box(A, 531, "Start Date + Time arrives", "Form opens automatically", kind="event", w=190, h=42)
    line([(A+95, 552), (S-97, 552)], dashed=True)
    s.append(f'<text x="{(A+95+S-97)/2}" y="546" class="lbl" text-anchor="middle">notice</text>')

    # ── student lane
    box(S, 531, "Notice received", "SIS bell icon and/or email", kind="event", w=190, h=42)
    line([(S, 573), (S, 589)])
    box(S, 591, "Open FeedBack Form", "Pick Session + Feedback Type", stage="5")
    line([(S, 641), (S, 655)])
    box(S, 657, "Answer the questions", "* marks mandatory questions")
    line([(S, 707), (S, 719)])
    diamond(S, 751, "Finished now?", w=140, h=60)
    line([(S-70, 751), (S-112, 751), (S-112, 682), (S-101, 682)])
    s.append(f'<text x="{S-116}" y="723" class="lbl" text-anchor="end">No:</text>'
             f'<text x="{S-116}" y="733" class="lbl" text-anchor="end">Save Draft,</text>'
             f'<text x="{S-116}" y="743" class="lbl" text-anchor="end">return later</text>')
    line([(S, 781), (S, 790)])
    s.append(f'<text x="{S+8}" y="789" class="lbl">Yes</text>')
    box(S, 792, "Submit Feedback", "Mandatory check · confirm · final", kind="pill", w=198, h=40)

    # ── supervisor lane
    box(M, 120, "Waiting for the survey", "Nothing to monitor yet", kind="event", w=190, h=42)
    line([(M, 162), (M, 589)], dashed=True)
    s.append(f'<text x="{M+6}" y="380" class="lbl">survey opens</text>')
    box(M, 591, "Monitor the Dashboard", "Tiles · Completion · Status table", stage="6A")
    line([(M, 641), (M, 666)])
    diamond(M, 700, "Pending students", "& window open?", w=150, h=64)
    # yes -> reminder back to the student
    line([(M-75, 700), (468, 700), (468, 616), (S+101, 616)], dashed=True)
    s.append(f'<text x="{M-80}" y="694" class="lbl" text-anchor="end">Yes</text>'
             f'<text x="484" y="657" class="lbl">Send Reminder</text>'
             f'<text x="484" y="667" class="lbl">(SIS / Email)</text>')
    line([(M, 732), (M, 790)])
    s.append(f'<text x="{M+7}" y="764" class="lbl">No · window closed</text>')
    box(M, 792, "Read results · Export", "Dashboard tabs · Feedback Report (6B)", kind="pill", w=198, h=40)
    # response recorded feeds the dashboard
    line([(S+99, 812), (M-101, 812)], dashed=True)
    s.append(f'<text x="{(S+99+M-99)/2}" y="806" class="lbl" text-anchor="middle">data</text>')

    s.append("</svg>")
    return "".join(s)

# ── pages ────────────────────────────────────────────────────────────────
PAGES = []  # (section label for header, html, toc entries [(title, anchor, level)])

def page(section, body, toc=None, cls=""):
    PAGES.append(dict(section=section, body=body, toc=toc or [], cls=cls))

# Page 1 — cover (built later, needs page numbers)
page("Cover", "", cls="cover")
# Page 2 — contents (built later)
page("Contents", "")

# Page 3 — getting started
page("Getting Started", "".join([
    stage_banner("BEFORE YOU BEGIN", "Getting Started", path("Academics module", "Others"),
                 "The Survey / Feedback module lets a school build its own student surveys in the SIS, open them to "
                 "the right students for a set window, and read the results on a dashboard or in Excel."),
    h2("Who does what"),
    table(["Role", "Responsibilities", "Stages"], [
        [b("School Admin"), "Creates the survey, writes and maps its questions, and schedules when it opens and for whom.", "1 – 4"],
        [b("Student"), "Answers the survey from their own SIS account while it is open.", "5"],
        [b("Supervisor / Admin"), "Tracks completion, reminds students who have not answered, and reads or exports the results.", "6A · 6B"],
    ], ["22%", "63%", "15%"]),
    h2("Where to find each page"),
    table(["Stage", "Page", "Menu path"], [
        ["1", b("Feedback Type"), path("Others", "Feedback Type")],
        ["2", b("Feedback Question Master"), path("Others", "Feedback Question Master")],
        ["3", b("FeedBack Question Mapping"), path("Others", "FeedBack Question Mapping")],
        ["4", b("Feedback Activity"), path("Others", "Feedback Activity")],
        ["5", b("FeedBack Form"), path("Others", "FeedBack Form")],
        ["6A", b("FeedBack Dashboard"), path("Others", "FeedBack Dashboard")],
        ["6B", b("Feedback Report"), path("Sectioning", "Subject Registration Report")],
    ], ["10%", "38%", "52%"]),
    h2("Key terms"),
    table(["Term", "Meaning"], [
        [b("Feedback Type"), "One survey, e.g. <i>Teacher Evaluation SY 26-27 SEM I</i>. Every other page refers back to it."],
        [b("Feedback Mode"), "The kind of survey — Course Teacher, General or Course Exit Feedback. It sets the form layout and dashboard."],
        [b("Mapping"), "Links a question to a year-semester (e.g. <b>Y1S1</b>), deciding which questions each student sees."],
        [b("Feedback Activity"), "The schedule: when the survey is open and which campus, colleges, courses and semesters it covers."],
        [b("Value"), "The number behind each answer choice (e.g. <i>Excellent = 5</i>). Ratings and scores use Values."],
        [b("NPS"), "Net Promoter Score — an optional score for a 0–10 recommendation question on Course Teacher surveys."],
    ], ["22%", "78%"]),
]), toc=[("Getting Started", "getting-started", 1)])

# Page 4 — flowchart
page("Process Flowchart", "".join([
    '<div class="opener flowhead" id="flowchart"><div class="kicker">OVERVIEW · STAGES 1 – 6</div><h1>Process Flowchart</h1></div>',
    flowchart(),
    '<div class="legend">'
    '<span><i class="lg proc"></i>Step</span>'
    '<span><i class="lg opt"></i>Optional step</span>'
    '<span><i class="lg dec"></i>Decision</span>'
    '<span><i class="lg ev"></i>Event</span>'
    '<span><i class="lg pill"></i>Start / finish</span>'
    '<span><i class="lg dash"></i>Notice, reminder or data</span>'
    '</div>',
]), toc=[("Process Flowchart", "flowchart", 1)], cls="flowpage")

# Page 5 — launch checklist
page("Launch Checklist", "".join([
    stage_banner("PLANNING", "Survey Launch Checklist", path("Stages 1 – 6"),
                 "Use this checklist to set up a survey from scratch. The stages must be done in order: each page "
                 "only offers what the previous page saved.", label="Covers"),
    table(["", "Task", "Where", "Done when…"], [
        ['<span class="tick"></span>', "Create the survey and choose its Mode", "Feedback Type", "The Type is listed as <b>ACTIVE</b>"],
        ['<span class="tick"></span>', "Write every question, with Answers and Values; give each a unique Sequence No.", "Feedback Question Master", "All questions are listed under the Type"],
        ['<span class="tick"></span>', "For Course Teacher surveys: set up any NPS question and check its buckets", "Feedback Question Master", "Every answer Value falls in exactly one bucket"],
        ['<span class="tick"></span>', "Map the questions to each year-semester taking the survey", "FeedBack Question Mapping", "Each Semester's rows show <b>Active</b>"],
        ['<span class="tick"></span>', "Confirm teachers are assigned to every subject (Course Teacher surveys)", "Block Section Teacher", "Every subject has a teacher"],
        ['<span class="tick"></span>', "Schedule the activity: window, campus, colleges, courses, semesters, notifications", "Feedback Activity", "Rows appear in the Activity List as <b>STARTED</b>"],
        ['<span class="tick"></span>', "Check the scope with <b>Show</b> on each activity row", "Feedback Activity", "Courses and semesters are correct"],
        ['<span class="tick"></span>', "After the window opens, watch completion and send reminders", "FeedBack Dashboard", "Completion % is where you need it"],
        ['<span class="tick"></span>', "After the window closes, read results and export the workbook", "Dashboard · Subject Registration Report", "Report downloaded"],
    ], ["5%", "47%", "24%", "24%"], cls="check"),
    callout("important", "Check every question carefully <b>before</b> the survey opens. As soon as any student saves an answer — "
            "even a draft — the question is locked and can no longer be edited.", "IMPORTANT"),
    h2("Recommended timeline"),
    table(["When", "What to do"], [
        [b("2 weeks before"), "Agree the questions and answer scales with the requesting office. Create the Type and write the questions."],
        [b("1 week before"), "Map the questions, confirm teacher assignments, and schedule the activity with its notifications switched on."],
        [b("Opening day"), "Students are notified automatically when the Start Date and Start Time arrive. Check the dashboard shows the expected Total Eligible."],
        [b("During the window"), "Review completion every few days and remind pending students — no more than once a day."],
        [b("After closing"), "Read the results on the dashboard and download the Feedback Report for filing or review."],
    ], ["22%", "78%"]),
]), toc=[("Survey Launch Checklist", "launch-checklist", 1)])

# Page 6 — Stage 1
page("Stage 1 · Feedback Type", "".join([
    stage_banner("STAGE 1 · DEFINE", "Feedback Type", path("Others", "Feedback Type"),
                 "A Feedback Type is the survey itself. Create one for every survey you run — it is the record every "
                 "later page builds on."),
    h2("The fields"),
    table(["Field", "Required", "What to enter"], [
        [b("Feedback Type"), "Yes", "The survey's name, as staff will see it in every dropdown. Include the term — for example <i>Course Exit SY 26-27 SEM I</i>."],
        [b("Feedback Mode"), "Yes", "<b>Course Teacher Feedback</b>, <b>General Feedback</b> or <b>Course Exit Feedback</b>."],
        [b("Active Status"), "—", "Ticked by default. Only Active Types appear on the other pages."],
        [b("Add Note"), "—", "Opens a <b>Note</b> box for internal remarks. Students never see it."],
    ], ["22%", "12%", "66%"]),
    h2("Choosing the Feedback Mode"),
    table(["Mode", "Use it for", "What students see", "Results shown on"], [
        [b("Course Teacher Feedback"), "Rating each teacher, subject by subject", "A grid with one column per subject and the teacher's name", "Course Teacher Feedback tab — Top Box, Final Rating, NPS"],
        [b("General Feedback"), "Campus-wide questions answered once", "A simple list of questions", "General / Course Exit tab"],
        [b("Course Exit Feedback"), "End-of-course or exit surveys answered once", "A simple list of questions", "General / Course Exit tab"],
    ], ["24%", "24%", "26%", "26%"]),
    callout("note", "Settle the Mode before writing questions. NPS questions are only available on <b>Course Teacher Feedback</b> surveys.", "NOTE"),
    h2("Creating a Feedback Type"),
    steps([
        ("Open the page", f"Go to {path('Others', 'Feedback Type')}."),
        ("Enter the name and Mode", f"Type the survey name in {b('Feedback Type')} and pick its {b('Feedback Mode')}."),
        ("Add a note (optional)", f"Click {b('Add Note')} and enter any internal reference, such as the requesting office."),
        ("Submit", f"Leave {b('Active Status')} ticked and click {b('Submit')}. The Type appears in the list below."),
    ]),
    p(f"To change a Type, click its edit icon, make the change and {b('Submit')}. To retire a survey, untick {b('Active Status')}."),
]), toc=[("Stage 1 · Feedback Type", "s1", 1)])

# Page 7 — Stage 2 (1/3)
page("Stage 2 · Feedback Question Master", "".join([
    stage_banner("STAGE 2 · AUTHOR", "Feedback Question Master", path("Others", "Feedback Question Master"),
                 "This is where each question is written, together with its answer choices. Questions belong to one "
                 "Feedback Type."),
    h2("The fields"),
    table(["Field", "Required", "What to enter"], [
        [b("Feedback Type"), "Yes", "The survey the question belongs to. Only Active Types are listed."],
        [b("Feedback Question"), "Yes", "The question exactly as students will read it (up to 500 characters)."],
        [b("Ans. Option Type"), "Yes", "<b>Objective</b> (pick one answer), <b>Descriptive</b> (free text) or <b>Linear Scale</b> (a numbered rating, e.g. 0–10)."],
        [b("Sequence No."), "Yes", "The question's position on the form. Use a <b>different number for every question</b> in the survey."],
        [b("Check for Mandatory"), "—", "Ticked by default. Students must answer mandatory questions before they can submit."],
        [b("Active Status"), "—", "Ticked by default. Untick to take a question out of use without deleting it."],
        [b("Is this an NPS question?"), "—", "Shown only for Course Teacher surveys on Linear Scale questions. See page {p_nps}."],
    ], ["26%", "11%", "63%"]),
    h2("Adding a question"),
    steps([
        ("Choose the survey and type", f"Pick the {b('Feedback Type')}, enter the question, and choose the {b('Ans. Option Type')}."),
        ("Set its position", f"Enter a unique {b('Sequence No.')} and decide whether it is mandatory."),
        ("Add the answer choices", f"For Objective and Linear Scale questions, fill in the {b('Answer Options')} table that appears — one row per choice, "
                                   f"with its {b('Answers')} label and its {b('Value')}. Click {b('Add New Option')} for more rows."),
        ("Submit", f"Click {b('Submit')}. The message <i>Feedback Question added successfully!</i> confirms the save, and the question appears in the {b('Feedback Question List')}."),
    ]),
    callout("important", "Two questions with the same Sequence No. share one column in the Feedback Report, so one of their answers will not show there. "
            "Number questions 1, 2, 3… with no repeats.", "IMPORTANT"),
]), toc=[("Stage 2 · Feedback Question Master", "s2", 1)])

# Page 8 — Stage 2 (2/3)
page("Stage 2 · Feedback Question Master", "".join([
    h2("Answer choices and Values", "values"),
    p(f"Every Objective and Linear Scale answer carries a {b('Value')}. Ratings, Top Box and scores are calculated from Values, "
      f"never from the labels, so the rule is simple: <b>the best answer gets the highest Value.</b>"),
    table(["Answers", "Value"], [["Excellent", "5"], ["Good", "4"], ["Average", "3"], ["Poor", "2"], ["Very Poor", "1"]], ["50%", "50%"], cls="narrow"),
    callout("note", "Questions that should be rated together must use <b>identical</b> answers and Values, spelled the same way. "
            "The dashboard rates each distinct answer scale separately.", "TIP"),
    h2("NPS questions (Course Teacher surveys only)", "nps"),
    p(f"An NPS question asks how likely a student is to recommend something, on a 0–10 {b('Linear Scale')}. Tick "
      f"{b('Is this an NPS question?')} and an {b('NPS Bucket Configuration')} grid opens with the classic buckets:"),
    table(["Bucket", "Min Value", "Max Value", "Weight"], [
        ["Detractor", "0", "6", "−1"], ["Passive", "7", "8", "0"], ["Promoter", "9", "10", "+1"]], cls="narrow"),
    p(f"Use {b('+ Add Bucket')} for extra buckets, or {b('Reset to classic NPS')} to restore the defaults. Each question's score is "
      f"<b>Σ (bucket weight × % of the question's respondents in that bucket)</b> — with the defaults, % Promoters − % Detractors."),
    p("<b>Example:</b> 40 students answer — 8 Detractors (20%), 12 Passives (30%), 20 Promoters (50%). Score = (−1 × 20) + (0 × 30) + (1 × 50) = <b>+30</b>."),
    callout("warning", "Before saving, check that every answer Value falls in <b>exactly one</b> bucket:"
            "<ul><li><b>No gaps</b> — with Detractor 0–6 and Passive 8–8, an answer of 7 counts nowhere.</li>"
            "<li><b>No overlaps</b> — with Detractor 0–6 and Passive 6–8, an answer of 6 counts twice.</li></ul>", "CHECK YOUR BUCKETS"),
    p("NPS questions are kept out of the Top Box and Final Rating and get their own section on the dashboard."),
]), toc=[("Answer choices and NPS", "values", 2)])

# Page 9 — Stage 2 (3/3)
page("Stage 2 · Feedback Question Master", "".join([
    h2("Uploading questions from Excel", "upload"),
    p(f"For long surveys, the {b('Upload Feedback Question')} panel imports many questions at once. Only {b('Objective')} and "
      f"{b('Descriptive')} questions can be uploaded — add Linear Scale and NPS questions one at a time on the form."),
    steps([
        ("Download the template", f"Click {b('Download Blank Sheet')}. The workbook has three tabs; you fill in only <b>Feedback Questions</b>."),
        ("Fill one row per question", "Use the six columns below. Copy Feedback Type names from the template's Feedback Type tab so they match exactly."),
        ("Upload", f"Click {b('Choose File')}, select the workbook, then click {b('Upload(Excel)')}. Check the list afterwards."),
    ]),
    table(["Column", "What to enter"], [
        [b("Feedback Type"), "The survey name, exactly as saved"],
        [b("Feedback Question"), "The question text"],
        [b("Ans Option Type"), "<code>Objective</code> or <code>Descriptive</code>"],
        [b("Sequence No"), "A unique position number"],
        [b("Check for Mandatory"), "<code>TRUE</code> or <code>FALSE</code>"],
        [b("Answer Options"), "<code>Label:Value;Label:Value</code> — e.g. <code>Excellent:5;Good:4;Average:3;Poor:2</code>. Blank for Descriptive."],
    ], ["30%", "70%"]),
    h2("Changing a question", "locking"),
    p(f"Click the edit icon in a question's {b('Action')} column, make the change and click {b('Submit')}."),
    callout("important", "<b>A question locks as soon as any student saves an answer to it</b> — a submitted response or just a draft. "
            "Its edit icon disappears, and its wording, answers, Values and NPS buckets can no longer be changed. This keeps every "
            "recorded answer tied to the question exactly as the student saw it.", "QUESTIONS LOCK ONCE ANSWERED"),
    h3("To correct a question that students have already answered"),
    steps([
        ("Create a corrected question", "Write a new question on this page with the right wording or answers."),
        ("Swap it in", "On FeedBack Question Mapping, tick the new question together with the others that should stay, and untick the old one (see page {p_map})."),
        ("Result", "Answers already given stay with the original question; new answers go to the corrected one. Both appear in the reports."),
    ]),
]), toc=[("Uploading and changing questions", "upload", 2)])

# Page 10 — Stage 3
page("Stage 3 · FeedBack Question Mapping", "".join([
    stage_banner("STAGE 3 · WIRE", "FeedBack Question Mapping", path("Others", "FeedBack Question Mapping"),
                 "Mapping decides which questions each year-semester sees. A question only appears on a student's "
                 "form once it is mapped to that student's Semester."),
    h2("Mapping questions to a Semester"),
    steps([
        ("Select the survey", f"Choose the {b('Feedback Type')}. The {b('Feedback Question')} list fills with that survey's Active questions."),
        ("Select the Semester", f"Choose the year-semester, such as {b('Y1S1')}. Map one Semester at a time."),
        ("Tick the questions", f"Open {b('Feedback Question')} and tick every question for that Semester — {b('Select all')} ticks them all."),
        ("Submit", f"Leave {b('Active Status')} ticked and click {b('Submit')}. Each question appears in the {b('Questions')} list below as its own row."),
        ("Repeat", "Map each other Semester that will take the survey. A Semester with no mapping cannot be scheduled on Feedback Activity."),
    ]),
    callout("important", "<b>Submit saves the whole Type + Semester set.</b> Ticked questions are saved with the Active Status shown; "
            "any question already mapped to that Type and Semester but left <b>unticked</b> is set to <b>Inactive</b>. "
            "When adding or changing one question, always tick every question that should stay.", "HOW SUBMIT WORKS"),
    h2("Common changes"),
    table(["To…", "Do this"], [
        [b("Add a question to a live survey"), "Write it on Feedback Question Master, then here select the Type and Semester and tick it <b>together with all the questions already mapped</b>. Students who have not submitted see it straight away."],
        [b("Drop one question for a Semester"), "Click <b>Edit</b> on any row of that Semester, tick every question that stays, untick the one to drop, keep Active Status ticked, and Submit."],
        [b("Switch off a Semester's whole set"), "Click <b>Edit</b>, untick <b>Active Status</b> and Submit — every ticked question becomes Inactive."],
        [b("Bring a question back"), "Edit the Semester, tick it along with the others that are live, keep Active Status ticked, and Submit."],
    ], ["30%", "70%"]),
    callout("note", "Before clicking Submit after <b>Edit</b>, open the Feedback Question list and check exactly which questions are ticked — "
            "the form does not always pre-select the saved set. Afterwards, search the Questions list for the Type to confirm the result.", "CHECK BEFORE AND AFTER"),
]), toc=[("Stage 3 · FeedBack Question Mapping", "s3", 1)])

# Page 11 — Stage 4 (1/2)
page("Stage 4 · Feedback Activity", "".join([
    stage_banner("STAGE 4 · SCHEDULE", "Feedback Activity", path("Others", "Feedback Activity"),
                 "The activity decides when the survey is open and which students receive it. Nothing reaches "
                 "students until an activity is saved and its start time arrives."),
    h2("The fields"),
    table(["Field", "Required", "What to enter"], [
        [b("Feedback Type"), "Yes", "The survey to open."],
        [b("Session"), "Yes", "The academic session, e.g. <i>SY 26-27 SEM I</i>."],
        [b("Campus"), "Yes", "Choose first — it fills the College list."],
        [b("College"), "Yes", "One or more colleges on that campus."],
        [b("Course"), "Yes", "Tick the courses to include, from every selected college."],
        [b("Semester"), "Yes", "Tick the year-semesters. Only Semesters mapped in Stage 3 are listed."],
        [b("Start Date / End Date"), "Yes", "The window, as DD/MM/YYYY."],
        [b("Start Time / End Time"), "—", "Pre-filled with 12:00 AM. Change them with the clock button."],
        [b("Activity Status"), "Yes", "<b>Started</b> opens the survey during its window; <b>Stopped</b> pauses it."],
        [b("SIS Notification / Email Notification"), "—", "Under <b>Notification Settings</b>; both on by default. Choose how students are told the survey is open."],
    ], ["30%", "11%", "59%"]),
    h2("Scheduling a survey"),
    steps([
        ("Choose the survey and session", f"Select the {b('Feedback Type')} and {b('Session')}."),
        ("Choose who takes it", f"Select the {b('Campus')}, then one or more {b('Colleges')}, then tick the {b('Courses')} and {b('Semesters')}."),
        ("Set the window", f"Enter the {b('Start Date')} and {b('End Date')}, and adjust the times if needed."),
        ("Choose notifications", f"Leave {b('SIS Notification')} and/or {b('Email Notification')} on."),
        ("Submit", f"Keep {b('Activity Status')} on {b('Started')} and click {b('Submit')}. <i>Activity saved successfully.</i> confirms it."),
        ("Check the scope", f"Click {b('Show')} on each new row in the {b('Feedback Activity List')} to confirm the courses and semesters."),
    ]),
]), toc=[("Stage 4 · Feedback Activity", "s4", 1)])

# Page 12 — Stage 4 (2/2)
page("Stage 4 · Feedback Activity", "".join([
    h2("When students are notified", "notify"),
    p("The “form is open” notice is sent when the activity's <b>Start Date and Start Time</b> arrive — the moment the form opens — "
      "not when the activity is saved. You can schedule a whole term's surveys in advance without notifying anyone early."),
    table(["SIS Notification", "Email Notification", "Students receive"], [
        ["On", "On", "A notice under the bell icon in the SIS and an email (default)"],
        ["On", "Off", "The SIS notice only"],
        ["Off", "On", "The email only"],
        ["Off", "Off", "No notice — tell students another way"],
    ], ["22%", "22%", "56%"]),
    callout("warning", "An End Time of <b>12:00 AM</b> means the very <b>start</b> of the End Date. A survey ending <i>20/10/2026 12:00 AM</i> "
            "closes as 20 October begins. To keep the last day open, set the End Time to late evening, such as <b>11:59 PM</b>.", "MIND THE CLOSING TIME"),
    h2("Several colleges in one go"),
    p(f"Selecting several colleges saves <b>one activity per college</b> — the list shows a separate row for each, with the same window and "
      f"settings. Each row can then be edited or stopped on its own. The {b('College')} field is locked while editing a row."),
    h2("Pausing, changing and resuming"),
    steps([
        ("Open the activity", f"Click {b('Edit')} on its row in the {b('Feedback Activity List')}."),
        ("Make the change", f"Set {b('Activity Status')} to {b('Stopped')} to pause, or change the dates, times or notifications."),
        ("Submit", f"Click {b('Submit')}. A stopped activity blocks new submissions even inside its window; set it back to {b('Started')} to resume."),
    ]),
    h2("The Excel Report button"),
    p(f"{b('Excel Report')} on this page downloads <b>every</b> response across all surveys, sessions and colleges — the dropdowns on the form do "
      f"not filter it. For one survey or one college, use the Feedback Report instead (page {{p_rep}})."),
]), toc=[("Notifications, pausing and colleges", "notify", 2)])

# Page 13 — Stage 5 (1/2)
page("Stage 5 · FeedBack Form", "".join([
    stage_banner("STAGE 5 · COLLECT", "FeedBack Form", path("Others", "FeedBack Form"),
                 "Students answer surveys here, from their own SIS account. This page can be shared with students "
                 "as their how-to."),
    h2("Answering a survey (students)"),
    steps([
        ("Open the form", f"Log in to the SIS, click {b('Others')} in the top menu, and select {b('FeedBack Form')}. Your details load automatically."),
        ("Choose the survey", f"Pick the {b('Session')} and then the {b('Feedback Type')}. Only surveys open to you right now are listed."),
        ("Check the closing time", "A line beside <b>Student Feedback</b> shows when the survey closes — for example <i>Student Feedback Form is now open - closes 31-Dec-2026 12:00 AM</i>."),
        ("Answer the questions", "Questions marked with a red <b>*</b> are mandatory. <b>Completion Status</b> shows how far you have got."),
        ("Save or submit", f"Click {b('Save Draft')} to finish later, or {b('Submit Feedback')} when you are done. Confirm with {b('OK')}."),
    ]),
    h2("What the form looks like"),
    table(["Survey Mode", "Layout"], [
        [b("Course Teacher Feedback"), "A grid. Each row is a question; each column is one of your subjects, with the <b>teacher's name</b> under the subject code. Pick an answer from the <b>-- Select --</b> list in each cell, or type in the box for written questions. A <b>List</b> table underneath repeats your subjects and teachers."],
        [b("General / Course Exit Feedback"), "A single list. Each question has an <b>Ans:</b> line underneath — pick one of the options shown, or type your answer."],
    ], ["30%", "70%"]),
    callout("note", "Teacher names come from <b>Block Section Teacher</b>. If a name is wrong, the registrar corrects the assignment there — nothing needs changing on the survey.", "TEACHER NAMES"),
    callout("important", "Students: answer honestly — your feedback helps improve teaching and services. Finish before the closing time shown on the form, and always end with <b>Submit Feedback</b>.", "A NOTE FOR STUDENTS"),
]), toc=[("Stage 5 · FeedBack Form", "s5", 1)])

# Page 14 — Stage 5 (2/2)
page("Stage 5 · FeedBack Form", "".join([
    h2("Save Draft or Submit Feedback", "submit"),
    table(["Button", "What it does"], [
        [b("Save Draft"), "Keeps the answers so far without submitting. It does not check mandatory questions, so a half-finished form can always be saved and finished later."],
        [b("Submit Feedback"), "Checks that every mandatory question is answered, then asks <i>Once submitted, you cannot change your answers. Proceed?</i> Click <b>OK</b> to submit. The form then shows the answers read-only with a green <i>Feedback already submitted</i> banner and the date and time."],
    ], ["24%", "76%"]),
    callout("warning", "A survey left in <b>draft</b> when the window closes counts as <b>not submitted</b>. It does not appear in the results "
            "and the student stays Pending. Always finish with Submit Feedback.", "DRAFTS ARE NOT SUBMISSIONS"),
    h2("Messages students may see"),
    table(["Message", "Meaning"], [
        ["<i>Please answer all mandatory questions marked with *</i>", "A mandatory question is still blank — on a Course Teacher form, check every subject column."],
        ["<i>Feedback activity has ended. Submission is no longer allowed.</i>", "The window has closed; the buttons are hidden."],
        ["<i>Draft saved successfully.</i> / <i>Feedback submitted successfully.</i>", "The save or submission worked."],
    ], ["48%", "52%"]),
    h2("When a survey appears in the list"),
    p("A survey is listed for a student only when <b>all</b> of these are true:"),
    ul(["Its Feedback Activity is <b>Started</b> and today is inside its window.",
        "The student's college, course and semester are in the activity's scope.",
        "Questions are mapped to the student's Semester (Stage 3) and are Active."]),
    h2("Looking up a student's form (admins)"),
    p(f"Admins can open the same page to check where a student stands. Enter the student's number in {b('Search Student by Reg No')} "
      f"(format <code>##-####-######</code>), click {b('Search')}, then pick the Session and Feedback Type. The form shows blank, in draft, "
      f"or read-only once submitted."),
    callout("important", "The admin view is for looking only — it has no Save Draft or Submit Feedback button. Only the student can answer, from their own account.", "ADMINS CANNOT ANSWER FOR STUDENTS"),
]), toc=[("Save Draft, Submit and admin look-up", "submit", 2)])

# Page 15 — Stage 6A (1/3)
page("Stage 6A · FeedBack Dashboard", "".join([
    stage_banner("STAGE 6A · MONITOR", "FeedBack Dashboard", path("Others", "FeedBack Dashboard"),
                 "Use the dashboard while a survey is open to track completion and remind students, and after it closes "
                 "to read the results."),
    h2("Loading a survey"),
    steps([
        ("Choose the survey", f"Select the {b('Session')} and {b('Feedback Type')} (both required). {b('Campus')} and {b('College')} are optional filters."),
        ("Search", f"Click {b('Search')}. {b('Reset')} clears the filters."),
        ("Pick a tab", f"{b('Dashboard')} for completion and reminders; {b('Course Teacher Feedback')} or {b('General / Course Exit')} for results; {b('Excel Report')} for downloads."),
    ]),
    h2("Completion at a glance"),
    table(["Tile", "Meaning"], [
        [b("TOTAL ELIGIBLE"), "Students the survey was scheduled for, counted once each."],
        [b("SUBMITTED"), "Students who have submitted. Drafts are not counted."],
        [b("PENDING"), "Total Eligible − Submitted."],
        [b("COMPLETION %"), "Submitted ÷ Total Eligible × 100, shown to two decimals."],
    ], ["28%", "72%"]),
    p(f"{b('Completion by College')} shows a bar for each college, so you can see which is furthest behind."),
    h2("Reminding students who have not answered", "remind"),
    steps([
        ("Find pending students", f"In the {b('Student Feedback Status')} table, look for students marked {b('Pending')}. Check {b('LAST REMINDER SENT')} first."),
        ("Choose who to remind", f"Click {b('Send Reminder')} on one row, or tick several rows and click {b('Send Reminder to Selected')}."),
        ("Choose the channel and send", f"In the {b('Send reminder')} window, both {b('SIS Notification')} and {b('Email Notification')} start ticked — untick one if needed, then click {b('Send')}."),
    ]),
    callout("note", "Remind each student no more than once a day — <b>LAST REMINDER SENT</b> shows the date of their last reminder (blank means never).", "REMIND RESPONSIBLY"),
]), toc=[("Stage 6A · FeedBack Dashboard", "s6a", 1)])

# Page 16 — Stage 6A (2/3)
page("Stage 6A · FeedBack Dashboard", "".join([
    h2("Course Teacher Feedback results", "ctf"),
    p(f"Shown when the survey's Mode is Course Teacher Feedback. Set the {b('Report scope')} first:"),
    table(["Control", "Use"], [
        [b("Grouping level"), "<b>Teacher View</b> for one teacher, or <b>College Summary</b> for the whole selection."],
        [b("Teacher"), "The teacher to report on (Teacher View only)."],
        [b("Subject"), "One subject, or leave at <b>Please Select</b> for all of them."],
        [b("Total Respondents"), "Read-only — how many students answered for this scope."],
    ], ["28%", "72%"]),
    h3("How the figures are worked out"),
    table(["Figure", "Meaning"], [
        [b("Top Box"), "For each question, the share of students who chose its <b>highest-Value</b> answer. Counted only among students who answered that question."],
        [b("Final Rating"), "The plain average of the Top Box of every scored question. NPS and written questions are not included."],
        [b("Count matrix"), "How many students chose each answer, question by question — for checking figures by hand."],
        [b("NPS items"), "Each NPS question's weighted score, shown separately from the Final Rating."],
        [b("Descriptive answers"), "The written answers, with an <b>Export</b> button to download them."],
    ], ["22%", "78%"]),
    p("<b>Example:</b> three questions with Top Box results of 80%, 70% and 90% give a Final Rating of (80 + 70 + 90) ÷ 3 = <b>80%</b>."),
    callout("note", "If questions use different answer scales, the dashboard does not mix them: each <b>Scale</b> gets its own panel and Final Rating. "
            "NPS questions with different buckets are grouped into separate <b>Bucket sets</b> the same way. Use identical answers and Values "
            "to keep one overall Final Rating.", "ONE RATING PER SCALE"),
    h2("Reading an NPS score"),
    p("With the classic buckets the score runs from −100 to +100: above 0 means more promoters than detractors. Compare NPS scores "
      "only within the same bucket set, and never average them with the Final Rating."),
    h2("Reviewing a teacher's evaluation"),
    steps([
        ("Load the survey", f"Choose the Session and the Course Teacher survey, click {b('Search')}, and open the {b('Course Teacher Feedback')} tab."),
        ("Pick the teacher", f"Set {b('Grouping level')} to {b('Teacher View')} and choose the {b('Teacher')}; leave {b('Subject')} at {b('Please Select')}."),
        ("Read the headline", f"Note the {b('Final Rating')} and {b('Total Respondents')}. A low respondent count makes the figures less reliable."),
        ("Find strengths and gaps", "Compare the highest and lowest Top Box, then read the written answers for context."),
    ]),
]), toc=[("Course Teacher results", "ctf", 2)])

# Page 17 — Stage 6A (3/3)
page("Stage 6A · FeedBack Dashboard", "".join([
    h2("General / Course Exit results", "gce"),
    p("Shown for General Feedback and Course Exit Feedback surveys. Each question gets a card, read on its own — there is no overall score on this tab."),
    table(["Question type", "Card shows"], [
        [b("Answer choices"), "Number of respondents, a 100% bar of the answers, and the <b>TOP BOX</b> (when every answer has a Value)."],
        [b("Written answers"), "The number of responses, a searchable list, and an <b>Export</b> button."],
    ], ["28%", "72%"]),
    h3("Breaking results down by group"),
    p(f"Set {b('Breakdown by')} to {b('College')}, {b('Course')} or {b('Year Level')} to compare groups:"),
    ul(["A <b>Completion by …</b> table appears, listing Eligible, Submitted, Pending and Completion for each group.",
        "Every answer-choice card splits into one row per group, under an <b>All respondents</b> row, with each group's "
        "difference from the overall figure in percentage points (<b>± pts</b>).",
        "Groups with fewer than 10 respondents are tagged <b>low n</b> and listed last — treat them with care.",
        f"{b('Sort groups')} orders the rows — <b>Weakest First</b> shows the groups to follow up first."]),
    p(f"The {b('Submissions over time')} chart shows submissions per day across the window — useful for seeing whether a reminder made a difference."),
    h2("Excel Report tab", "xl"),
    table(["Report", "What it lists"], [
        [b("Student Wise"), "Every eligible student with their submission <b>Status</b> and submitted date — who has and has not answered."],
        [b("Course Wise"), "Completion per course and year-semester: Total Eligible, Submitted, Pending and Completion %."],
    ], ["28%", "72%"]),
    p(f"Switch between them with the two buttons and click {b('Download Excel')}."),
    h2("Comparing colleges or year levels"),
    steps([
        ("Load the survey", f"Choose the Session and a General or Course Exit survey, click {b('Search')}, and open the {b('General / Course Exit')} tab."),
        ("Choose the grouping", f"Set {b('Breakdown by')} to {b('College')}, {b('Course')} or {b('Year Level')}."),
        ("Sort the groups", f"Set {b('Sort groups')} to {b('Weakest First')} to bring the lowest completion or Top Box to the top."),
        ("Act on it", "Remind pending students in the weakest groups from the Dashboard tab, or share the question results with the colleges concerned."),
    ]),
    callout("note", "The dashboard figures update as students submit. Drafts never count until they are submitted.", "LIVE FIGURES"),
]), toc=[("General / Course Exit results", "gce", 2)])

# Page 18 — Stage 6B
page("Stage 6B · Feedback Report", "".join([
    stage_banner("STAGE 6B · EXPORT", "Feedback Report", path("Sectioning", "Subject Registration Report"),
                 "A formatted Excel workbook of the submitted responses, for review, filing and accreditation."),
    h2("Generating the report"),
    steps([
        ("Open the page", f"Go to {path('Sectioning', 'Subject Registration Report')} and set {b('Report Type')} to {b('Feedback Report')}."),
        ("Set the scope", f"Select the {b('Session')}, {b('Campus')} and {b('College')} (all required)."),
        ("Narrow it (optional)", f"Pick {b('Course')}, {b('Semester')}, {b('Subject Type')} or {b('Subjects')} to report on less than the whole college."),
        ("Download", f"Click {b('Report')}. The workbook <b>Feedback Report.xlsx</b> downloads."),
    ]),
    h2("What is in the workbook"),
    table(["Sheet", "Contents"], [
        [b("Feedback Report"), "Every response across all survey types, with answers in <b>Q1, Q2 …</b> columns and an <b>AVG_RATING</b>."],
        [b("Question Wise Feedback"), "One row per student per question, with the question text in full — easiest for reading one question."],
        [b("Course Teacher Feedback"), "One row per student per subject, including the <b>TEACHER</b>."],
        [b("General Feedback / Course Exit Feedback"), "One row per response for each of those survey types."],
        [b("Question Master"), "Every question with its answer choices and Values — a key to the Q columns."],
    ], ["32%", "68%"]),
    ul(["<b>Q1, Q2 …</b> follow each question's Sequence No.; answers read as <i>Label - Value</i>, e.g. <i>Good - 4</i>.",
        "<b>AVG_RATING</b> is the average of the Values of a response's scored answers. Written answers are left out. "
        "A 0–10 NPS answer therefore weighs more than a 1–5 rating.",
        "Only <b>submitted</b> responses are included. To see who has not answered, use the dashboard."]),
    h2("Which output should I use?"),
    table(["I need…", "Use"], [
        ["Completion, reminders and charts while the survey is open", "FeedBack Dashboard"],
        ["A list of who has and has not answered", "Dashboard → Excel Report → Student Wise"],
        ["A formatted workbook for one session, campus and college", "Feedback Report"],
        ["Every response in the system, to filter myself", "Excel Report button on Feedback Activity"],
    ], ["58%", "42%"]),
]), toc=[("Stage 6B · Feedback Report", "s6b", 1)])

# Page 19 — Troubleshooting
page("Troubleshooting", "".join([
    stage_banner("HELP", "Troubleshooting", path("All stages"),
                 "Most problems come from a step earlier in the chain. Work through the likely cause before raising a ticket.", label="Covers"),
    table(["Problem", "Likely cause", "What to do"], [
        ["A dropdown on a later page is empty", "The record it needs is missing or <b>Inactive</b>", "Check the previous stage — e.g. the Type is Active and has questions."],
        ["A Semester is missing on Feedback Activity", "No questions are mapped to it for that Type", "Map questions to that Semester on FeedBack Question Mapping."],
        ["Other questions in a Semester turned Inactive", "The mapping was saved with only some questions ticked", "Edit the Semester, tick every question that should be live, and Submit."],
        ["A student cannot see the survey", "Out of scope, window not open, or activity Stopped", "Check the activity's dates, status and scope (<b>Show</b>), then the mapping."],
        ["A question is missing from the form", "Not mapped to the student's Semester, or Inactive", "Check its row on FeedBack Question Mapping."],
        ["Students were not notified", "Start Date and Time not reached, or both notifications off", "Check the activity row; ask students to check spam for the email."],
        ["The survey closed a day early", "End Time left at 12:00 AM", "Set the End Time to late evening on the End Date."],
        ["No edit icon on a question", "Students have already answered it", "Create a corrected question and swap it in on the mapping."],
        ["An NPS score skips or double-counts answers", "A gap or overlap in the buckets", "Fix the bucket ranges before the survey opens."],
        ["Several Final Ratings instead of one", "Questions use different answer scales", "Use identical answers and Values for questions rated together."],
        ["A student answered but shows Pending", "The form was only saved as a draft", "Ask the student to open it and click Submit Feedback before the window closes."],
        ["A Q column in the report shows the wrong answer", "Two questions share a Sequence No.", "Read them on Question Wise Feedback; give future questions unique numbers."],
    ], ["31%", "33%", "36%"], cls="small"),
    callout("note", "If the steps above do not solve it, raise a ticket with: the <b>Feedback Type</b> name, the <b>Session</b>, the page and what you clicked, "
            "the student number if one student is affected, and a screenshot of the screen or message.", "RAISING A SUPPORT TICKET"),
]), toc=[("Troubleshooting", "trouble", 1)])

# Page 20 — FAQ
def faq(q, a):
    return f'<div class="faq"><div class="q">{q}</div><div class="a">{a}</div></div>'
page("Frequently Asked Questions", "".join([
    stage_banner("HELP", "Frequently Asked Questions", path("All stages"), "Quick answers to the questions campuses ask most.", label="Covers"),
    faq("What is the difference between a Feedback Type and a Feedback Mode?",
        "The Type is the survey you create and name. The Mode is the kind of survey it is — one of three fixed choices. Many Types can share one Mode."),
    faq("Can one activity cover several colleges?",
        "Yes. Select every college that should take it; the SIS saves one row per college so each can be managed separately."),
    faq("Can an admin submit a survey for a student?",
        "No. Admins can look up a student's form, but only the student can save or submit it, from their own account."),
    faq("Does a student have to finish in one sitting?",
        "No. Save Draft keeps their answers. Only Submit Feedback records the response, and it must happen before the window closes."),
    faq("Can a student change answers after submitting?", "No. Submitted answers are final."),
    faq("Can I edit a question after students have answered it?",
        "No — it is locked. Create a corrected question and swap it in on FeedBack Question Mapping."),
    faq("When do students get the “form is open” notice?",
        "When the activity's Start Date and Start Time arrive, by SIS notification and/or email as chosen on the activity."),
    faq("Can I remind the same student twice in one day?",
        "Please don't — keep to one reminder a day. Check Last Reminder Sent before sending."),
    faq("Why are NPS questions left out of the Final Rating?",
        "An NPS score measures something different from a top-box rating, so it is shown in its own section instead."),
    faq("Can I delete a survey or a question?",
        "No. Records are kept so past responses stay intact. Untick Active Status to retire them."),
    faq("Which report should I send for accreditation?",
        "The Feedback Report from Subject Registration Report — it is formatted, filtered to one college, and includes teacher names."),
]), toc=[("Frequently Asked Questions", "faq", 1)])

# ── page-number substitutions ────────────────────────────────────────────
anchor_page = {}
for i, pg in enumerate(PAGES, 1):
    for (_, anc, _) in pg["toc"]:
        anchor_page[anc] = i
subs = {"p_nps": anchor_page["values"], "p_map": anchor_page["s3"], "p_rep": anchor_page["s6b"]}
for pg in PAGES:
    pg["body"] = pg["body"].replace("{p_nps}", str(subs["p_nps"])).replace("{p_map}", str(subs["p_map"])).replace("{p_rep}", str(subs["p_rep"]))
    pg["body"] = pg["body"].replace("{{p_rep}}", str(subs["p_rep"]))
TOTAL = len(PAGES)

# contents page
toc_rows = []
n1 = 0
for i, pg in enumerate(PAGES, 1):
    for (title, anc, lvl) in pg["toc"]:
        if lvl == 1:
            n1 += 1
            toc_rows.append(f'<a class="toc l1" href="#{anc}"><span class="tn">{n1}</span><span class="tt">{title}</span><span class="dots"></span><span class="pn">{i}</span></a>')
        else:
            toc_rows.append(f'<a class="toc l2" href="#{anc}"><span class="tn"></span><span class="tt">{title}</span><span class="dots"></span><span class="pn">{i}</span></a>')
PAGES[1]["body"] = (
    '<div class="opener"><div class="kicker">NAVIGATION</div><h1>Contents</h1></div>'
    '<div class="tocwrap">' + "".join(toc_rows) + '</div>'
    + callout("note", "This guide covers day-to-day use of the Survey / Feedback module. Screens and labels match the SIS as of the edition shown on the cover. Titles in this list are links.", "About this guide")
)

# cover
glance = [("Process Flowchart", "flowchart"), ("Survey Launch Checklist", "launch-checklist"),
          ("Stage 1 · Feedback Type", "s1"), ("Stage 2 · Feedback Question Master", "s2"),
          ("Stage 3 · FeedBack Question Mapping", "s3"), ("Stage 4 · Feedback Activity", "s4"),
          ("Stage 5 · FeedBack Form", "s5"), ("Stage 6A · FeedBack Dashboard", "s6a"),
          ("Stage 6B · Feedback Report", "s6b"), ("Troubleshooting and FAQ", "trouble")]
glance_html = "".join(f'<a href="#{a}"><span>{t}</span><span class="pn">{anchor_page[a]}</span></a>' for t, a in glance)
PAGES[0]["body"] = (
    '<div class="cvbar"></div>'
    '<div class="cvorg">PHINMA EDUCATION<span>STUDENT INFORMATION SYSTEM</span></div>'
    '<div class="cvtitle"><div class="cvkicker">CLIENT USER GUIDE</div>'
    '<h1>Survey / Feedback<br>Module</h1><div class="cvrule"></div>'
    '<p>Step-by-step instructions for setting up student surveys, collecting responses and reporting the results.</p></div>'
    '<table class="cvmeta"><tbody>'
    '<tr><th>Audience</th><td>Campus administrators, supervisors and academic operations teams</td></tr>'
    '<tr><th>Module</th><td>Academics — Survey / Feedback</td></tr>'
    '<tr><th>Scope</th><td>Survey set-up, scheduling, student responses, monitoring and reports (Stages 1 – 6)</td></tr>'
    f'<tr><th>Edition</th><td>December 2026 · {TOTAL} pages</td></tr>'
    '</tbody></table>'
    '<div class="cvglance"><div class="kicker">IN THIS GUIDE</div>' + f'<div class="cvlist">{glance_html}</div></div>'
    '<div class="cvfoot"><span>PHINMA Education</span><span>Survey / Feedback Module · User Guide</span></div>'
)

CSS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "style.css"), encoding="utf-8").read()

def render():
    out = [f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Survey / Feedback Module User Guide</title><style>{CSS}</style></head><body>']
    for i, pg in enumerate(PAGES, 1):
        cls = ("page " + pg["cls"]).strip()
        anchor = ""
        if i == 2:
            anchor = ' id="contents"'
        out.append(f'<section class="{cls}"{anchor}>')
        if pg["cls"] != "cover":
            out.append(f'<div class="runhead"><span>Survey / Feedback Module · User Guide</span><span>{html.escape(pg["section"])}</span></div>')
        if pg["toc"] and pg["cls"] != "flowpage" and not pg["body"].startswith('<div class="banner"') :
            # anchor for sub-section pages lives on the first h2 already; add a hidden one for safety
            pass
        # anchor for pages whose first element is a banner
        body = pg["body"]
        if pg["toc"]:
            anc = pg["toc"][0][1]
            if f'id="{anc}"' not in body:
                body = f'<a id="{anc}"></a>' + body
        out.append(f'<div class="content">{body}</div>')
        if pg["cls"] != "cover":
            out.append(f'<div class="runfoot"><span>PHINMA Education · Student Information System</span><a href="#contents">Contents</a><span class="pg">{i} / {TOTAL}</span></div>')
        out.append("</section>")
    out.append("</body></html>")
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("".join(out))
    print("wrote", OUT, "pages", TOTAL)

render()
