import streamlit as st
import pandas as pd
import re
import base64
import os
import io
import unicodedata
import json
import urllib.request
from datetime import date, datetime
from pathlib import Path
# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="CO-PO Management Internal",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)
st.write("NEW VERSION - DECEMBER 2026")
# ==================================================
# 2. SESSION STATE INITIALIZATION
# ==================================================

defaults = {
    "logged_in": False,
    "user_role": None,
    "user_name": None,
    "user_email": None,
    "teacher_courses": None,
    "selected_course_details": None,
    "open_data_entry": False
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value
# ==================================================
# 3. HELPER FUNCTIONS
# ==================================================

def normalize_email(value):
    """Remove surrounding spaces and convert an email to lowercase."""
    return str(value).strip().lower()

def logout_user():

    # Clear application login information

    st.session_state["logged_in"] = False
    st.session_state["user_role"] = None
    st.session_state["user_name"] = None
    st.session_state["user_email"] = None
    st.session_state["teacher_courses"] = None
    st.session_state["selected_course_details"] = None
    st.session_state["open_data_entry"] = False

    # Clear all teacher dropdown selections

    for key in list(st.session_state.keys()):

        if key.startswith("teacher_"):
            del st.session_state[key]

    # End Google authentication
    # Streamlit handles the logout rerun.

    st.logout()

# ==================================================
# 4. GOOGLE AUTHENTICATION
# ==================================================

if not st.user.get("is_logged_in", False):

    # Clear previous application session
    st.session_state["logged_in"] = False
    st.session_state["user_role"] = None
    st.session_state["user_name"] = None
    st.session_state["user_email"] = None
    st.session_state["teacher_courses"] = None
    st.session_state["selected_course_details"] = None
    st.session_state["open_data_entry"] = False

    # Clear previous teacher dropdown selections
    for key in list(st.session_state.keys()):
        if key.startswith("teacher_"):
            del st.session_state[key]

    # Show the designed front page only before Google login
    st.markdown("""
    <style>

    .stApp {
        background: linear-gradient(
            135deg,
            #20243A,
            #343B50,
            #20243A
        );
    }

    .block-container {
        padding-top: 0rem;
        padding-bottom: 0rem;
    }

    /* Main animation container */

    .intro-container {
        height: 82vh;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
    }

    /* Application name */

    .app-name {
        color: #E8D7B5;
        font-size: 45px;
        font-weight: 900;
        letter-spacing: 2px;
        text-transform: uppercase;
        text-shadow: 0px 4px 15px rgba(0,0,0,0.25);
        animation: titleAnimation 2s ease-in-out forwards;
    }

    /* Developer information */

    .developer-info {
        margin-top: 28px;
        text-align: center;
        opacity: 0;
        animation: developerAnimation 1.5s ease forwards;
        animation-delay: 1.8s;
    }

    .developer-name {
        color: #B99A62;
        font-size: 23px;
        font-weight: 800;
        letter-spacing: 1.5px;
        margin-bottom: 10px;
    }

    .department {
        color: #E8D7B5;
        font-size: 17px;
        font-weight: 500;
        letter-spacing: 1px;
        line-height: 1.9;
    }

    .college {
        color: #E8D7B5;
        font-size: 16px;
        font-weight: 400;
        letter-spacing: 0.5px;
    }

    /* College logo */

    .college-logo {
        width: 250px;
        height: auto;
        margin-top: 18px;
        object-fit: contain;
    }

    /* Animations */

    @keyframes titleMoveUp {

        0% {
            transform: translateY(100px);
            opacity: 0;
        }

        100% {
            transform: translateY(-180px);
            opacity: 1;
        }

    }

    @keyframes titleAnimation {

        0% {
            transform: translateY(100px) scale(0.8);
            opacity: 0;
        }

        50% {
            opacity: 1;
        }

        100% {
            transform: translateY(-20px) scale(1);
            opacity: 1;
        }

    }

    @keyframes developerAnimation {

        from {
            opacity: 0;
            transform: translateY(35px);
        }

        to {
            opacity: 1;
            transform: translateY(0);
        }

    }

    /* Button styling */

    div.stButton > button {
        background-color: #E8D7B5;
        color: #20243A;
        border-radius: 30px;
        border: none;
        min-height: 48px;
        font-size: 16px;
        font-weight: 700;
    }

    div.stButton > button:hover {
        background-color: white;
        color: #20243A;
        border: none;
    }
    
    </style>
    """, unsafe_allow_html=True)


# ==================================================
# LOGIN PAGE DESIGN
# ==================================================

    st.markdown("""
    <style>

    /* Keep the description below the Login control */
    .login-container {
        margin-top: 8px;
        text-align: center;
        color: #FFFFFF;
        width: 100%;
        opacity: 0;
        animation: loginAnimation 1s ease forwards;
        animation-delay: 3.3s;
    }

    .login-container p {
        color: #F7F5EF;
        font-size: 16px;
        line-height: 1.6;
        text-align: center;
        margin-top: 0;
    }

    /* Style only the Login button, not dashboard buttons */
    div.st-key-login_button {
        display: flex;
        flex-direction: column;
        align-items: center;
        width: 100% !important;
        visibility: hidden;
        opacity: 0;
        animation: loginAnimation 1s ease forwards;
        animation-delay: 3.3s;
    }

    div.st-key-login_button div.stButton {
        display: flex;
        justify-content: center;
        width: 100% !important;
    }

    div.st-key-login_button button {
        width: auto !important;
        min-height: 64px !important;
        margin: 0 auto !important;
        padding: 0.1rem 1rem !important;
        background: transparent !important;
        color: #E8D7B5 !important;
        border: none !important;
        box-shadow: none !important;
    }

    /* Streamlit puts the button label inside a paragraph */
    div.st-key-login_button button p {
        font-size: 44px !important;
        font-weight: 800 !important;
        line-height: 1.2 !important;
    }

    /* Show Login and description after the texts above */
    @keyframes loginAnimation {
        from {
            visibility: visible;
            opacity: 0;
            transform: translateY(35px);
        }

        to {
            visibility: visible;
            opacity: 1;
            transform: translateY(0);
        }
    }

    div.st-key-login_button button:hover {
        background: transparent !important;
        color: #FFFFFF !important;
        border: none !important;
        box-shadow: none !important;
    }

    div.st-key-login_button button:focus {
        outline: none !important;
        box-shadow: none !important;
    }

    </style>
    """, unsafe_allow_html=True)

    logo_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "Logo1.webp.png"
    )

    with open(logo_path, "rb") as logo_file:
        logo_base64 = base64.b64encode(logo_file.read()).decode()

    st.html(f"""
    <div class="intro-container">
        <div class="app-name">
            MIMAMSA PACE
        </div>

        <div class="developer-info">
            <div class="developer-name">
                Processing and Assessment for Continuous Evaluation
            </div>

            <div class="department">
                Department of Statistics
            </div>

            <div class="college">
                B.C.M. College, Kottayam (Autonomous)
            </div>

            <img
                src="data:image/png;base64,{logo_base64}"
                class="college-logo"
            />
        </div>
    </div>
    """)

    # Keep Login in the horizontal centre of the page.
    left_space, login_column, right_space = st.columns([1, 2, 1])

    with login_column:
        login_clicked = st.button("Login", key="login_button", use_container_width=True)

    if login_clicked:
        st.login()

    # This description remains directly below the Login heading.
    st.markdown("""
    <div class="login-container">
        <p>
            Sign in using your institutional Google account
            to access the academic management portal.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.stop()
# ==================================================
# 10. VERIFY GOOGLE ACCOUNT
# ==================================================

email = normalize_email(
    st.user.get("email", "")
)

email_verified = st.user.get(
    "email_verified", False
)


if (
    not email
    or email_verified is not True
    or not email.endswith("@bcmcollege.ac.in")
):

    st.session_state["logged_in"] = False

    st.error(
        "Access denied. Please sign in using your verified "
        "BCM College institutional Google account."
    )

    if st.button("Sign out"):
        logout_user()

    st.stop()
    
# ==================================================
# GLOBAL LOGOUT BUTTON
# ==================================================

header_col, logout_col = st.columns([8, 1])

with logout_col:

    if st.button(
        "Logout",
        key="top_logout",
        use_container_width=True
    ):

        logout_user()



# ==================================================
# 5. DATA CLEANING AND COLUMN HELPER FUNCTIONS
# ==================================================

def clean_text(value):

    if pd.isna(value):
        return ""

    return str(value).strip()


def normalise(value):

    value = clean_text(value).lower()

    value = unicodedata.normalize(
        "NFKD",
        value
    )

    value = "".join(
        char for char in value
        if not unicodedata.combining(char)
    )

    return re.sub(
        r"[^a-z0-9]",
        "",
        value
    )


def department_key(value):

    return normalise(value)


def find_column(df, possible_names):

    column_lookup = {
        normalise(col): col
        for col in df.columns
    }

    for name in possible_names:

        key = normalise(name)

        if key in column_lookup:
            return column_lookup[key]

    return None


# ==================================================
# 6. LOAD TEACHER DATA
# ==================================================

@st.cache_data(show_spinner=False)
def load_teacher_data(file_path):

    teachers = pd.read_excel(
        file_path,
        dtype=str
    )

    # Normalize column names

    teachers.columns = [
        clean_text(col).lower()
        for col in teachers.columns
    ]

    teachers = teachers.fillna("")

    required = [
        "course code",
        "semester",
        "course name",
        "course type",
        "offering department",
        "teacher name",
        "email id"
    ]

    missing = [
        col for col in required
        if col not in teachers.columns
    ]

    if missing:

        raise ValueError(
            "teachers.xlsx is missing these columns: "
            + ", ".join(missing)
        )

    # Clean all teacher data values

    for col in teachers.columns:

        teachers[col] = teachers[col].apply(
            clean_text
        )

    return teachers


# ==================================================
# 7. LOAD STUDENT DATA
# ==================================================

@st.cache_data(show_spinner=False)
def load_student_data(file_path):

    students = pd.read_csv(
        file_path,
        dtype=str,
        encoding="utf-8-sig",
        keep_default_na=False
    )

    # Clean column names

    students.columns = [
        clean_text(col)
        for col in students.columns
    ]

    # Standard column names and their alternatives

    aliases = {

        "student id": [
            "Student ID",
            "StudentID",
            "Student Id"
        ],

        "admission no": [
            "Admission No",
            "Admission Number",
            "AdmissionNo"
        ],

        "student name": [
            "Student Name",
            "Name"
        ],

        "batch": [
            "Batch"
        ],

        "category": [
            "Category",
            "Programme Type",
            "Program Type"
        ],

        "subject": [
            "Subject",
            "Department"
        ],

        "program title": [
            "Program Title",
            "Programme Title",
            "Course",
            "Course Title"
        ],

        "email id": [
            "Email Id",
            "Email ID",
            "Student Email Address",
            "Student Email",
            "Email"
        ]
    }

    rename_map = {}

    for standard_name, possible_names in aliases.items():

        found = find_column(
            students,
            possible_names
        )

        if found:

            rename_map[found] = standard_name

    students = students.rename(
        columns=rename_map
    )

    # Required student columns

    required = [
        "student id",
        "admission no",
        "student name",
        "batch",
        "category",
        "subject",
        "program title",
        "email id"
    ]

    missing = [
        col for col in required
        if col not in students.columns
    ]

    if missing:

        raise ValueError(
            "students.csv is missing these columns: "
            + ", ".join(missing)
        )

    # Clean student values

    for col in required:

        students[col] = students[col].apply(
            clean_text
        )

    return students


# ==================================================
# 8. LOAD COMBINED COURSE DATA
# ==================================================

@st.cache_data(show_spinner=False)
def load_course_data(
    file_path,
    teacher_data
):

    records = []

    # --------------------------------------------------
    # A. CONSOLIDATED COURSE FILE
    # --------------------------------------------------

    master = pd.read_excel(
        file_path,
        sheet_name=COURSE_SHEET,
        header=0,
        dtype=str
    )

    master = master.fillna("")

    required = [
        "Program Code",
        "Program",
        "Program Type",
        "Handling Department"
    ]

    missing = [
        col for col in required
        if col not in master.columns
    ]

    if missing:

        raise ValueError(
            "The All Courses sheet is missing these columns: "
            + ", ".join(missing)
        )

    for _, row in master.iterrows():

        title = clean_text(
            row.get("Program", "")
        )

        code_value = clean_text(
            row.get("Program Code", "")
        )

        if title and code_value:

            records.append({

                "Course Title": title,

                "Course Code": code_value,

                "Course Type": clean_text(
                    row.get("Program Type", "")
                ),

                "Department": clean_text(
                    row.get("Handling Department", "")
                ),

                "Source": "All_Courses_Consolidated.xlsx"
            })


    # --------------------------------------------------
    # B. TEACHER FILE COURSE INFORMATION
    # --------------------------------------------------

    for _, row in teacher_data.iterrows():

        title = clean_text(
            row.get("course name", "")
        )

        code_value = clean_text(
            row.get("course code", "")
        )

        if title and code_value:

            records.append({

                "Course Title": title,

                "Course Code": code_value,

                "Course Type": clean_text(
                    row.get("course type", "")
                ),

                "Department": clean_text(
                    row.get("offering department", "")
                ),

                "Source": "teachers.xlsx"
            })


    # --------------------------------------------------
    # C. CREATE FINAL COURSE DATAFRAME
    # --------------------------------------------------

    result = pd.DataFrame(records)

    if result.empty:

        raise ValueError(
            "No course titles and course codes "
            "were found in the Excel files."
        )

    # Create normalized comparison columns

    result["_title_key"] = (
        result["Course Title"].apply(normalise)
    )

    result["_type_key"] = (
        result["Course Type"].apply(normalise)
    )

    result["_department_key"] = (
        result["Department"].apply(department_key)
    )

    # Remove duplicate course records

    result = result.drop_duplicates(
        subset=[
            "_title_key",
            "Course Code",
            "_type_key",
            "_department_key"
        ]
    ).reset_index(drop=True)

    return result


# ==================================================
# 9. LOAD ALL DATA FILES
# ==================================================

COURSE_FILE = "All_Courses_Consolidated.xlsx"

COURSE_SHEET = "All Courses"

ASSESSMENT_TYPES = [
    "PA1",
    "PA2",
    "LE",
    "LM",
    "ND"
]

COMPONENT_TYPES = [
    "Theory",
    "Practical",
    "Project",
    "Viva",
    "Internship"
]
TEACHER_FILE = "teachers.xlsx"
STUDENT_FILE = "students.csv"


try:

    teachers = load_teacher_data(
        TEACHER_FILE
    )

    students = load_student_data(
        STUDENT_FILE
    )

    courses = load_course_data(
        COURSE_FILE,
        teachers
    )

except Exception as e:

    st.error(
        "Unable to load the required data files."
    )

    st.error(str(e))

    st.stop()


# ==================================================
# 10. FINAL REQUIRED COLUMN VALIDATION
# ==================================================

teacher_required = [
    "course code",
    "semester",
    "course name",
    "course type",
    "offering department",
    "teacher name",
    "email id"
]

student_required = [
    "student id",
    "admission no",
    "student name",
    "batch",
    "category",
    "subject",
    "program title",
    "email id"
]

course_required = [
    "Course Title",
    "Course Code",
    "Course Type",
    "Department",
    "Source"
]


missing_teacher = [
    col for col in teacher_required
    if col not in teachers.columns
]

missing_student = [
    col for col in student_required
    if col not in students.columns
]

missing_course = [
    col for col in course_required
    if col not in courses.columns
]


if missing_teacher or missing_student or missing_course:

    st.error(
        "Some required columns are missing from the data files."
    )

    if missing_teacher:

        st.write(
            "Missing teachers.xlsx columns:",
            missing_teacher
        )

    if missing_student:

        st.write(
            "Missing students.csv columns:",
            missing_student
        )

    if missing_course:

        st.write(
            "Missing course data columns:",
            missing_course
        )

    st.stop()

# ==================================================
# 11. IDENTIFY TEACHER OR STUDENT
# ==================================================

# Match teacher using institutional email

teacher_record = teachers[
    teachers["email id"].apply(normalize_email)
    == email
].copy()


# Match student using institutional email

student_record = students[
    students["email id"].apply(
        normalize_email
    )
    == email
].copy()
# --------------------------------------------------
# CHECK DUPLICATE REGISTRATION
# --------------------------------------------------

if (
    not teacher_record.empty
    and not student_record.empty
):

    st.session_state["logged_in"] = False

    st.error(
        "This email appears in both teacher and student records. "
        "Please contact the administrator."
    )

    if st.button("Sign out"):
        logout_user()

    st.stop()
  # ==================================================
# 12. TEACHER IDENTIFICATION
# ==================================================

elif not teacher_record.empty:

    # Retrieve teacher name from Excel

    teacher_name = str(
        teacher_record["teacher name"].iloc[0]
    ).strip()

    if not teacher_name:

        st.error(
            "Teacher name is missing in teachers.xlsx."
        )

        if st.button("Sign out"):
            logout_user()

        st.stop()

    # All courses belonging to this teacher's email

    matching_courses = teacher_record.copy()

    st.session_state["logged_in"] = True
    st.session_state["user_role"] = "Teacher"
    st.session_state["user_name"] = teacher_name
    st.session_state["user_email"] = email
    st.session_state["teacher_courses"] = matching_courses
# ==================================================
# 13. STUDENT IDENTIFICATION
# ==================================================

elif not student_record.empty:

    student = student_record.iloc[0]
    student_name = (
    str(student["student name"]).strip()
    )
    
    
   
    st.session_state["logged_in"] = True
    st.session_state["user_role"] = "Student"
    st.session_state["user_name"] = student_name
    st.session_state["user_email"] = email

    # Clear any previous teacher data

    st.session_state["teacher_courses"] = None
    st.session_state["selected_course_details"] = None
# ==================================================
# 14. UNREGISTERED USER
# ==================================================

else:

    st.session_state["logged_in"] = False

    st.error(
        "Your institutional email is authenticated, but it is not "
        "registered in the college teacher or student records."
    )

    if st.button("Sign out"):
        logout_user()

    st.stop()
# ==================================================
# 15. DROPDOWN RESET FUNCTIONS
# ==================================================

def reset_after_course_type():

    # Changing Course Type resets Semester and Course Name

    st.session_state.pop(
        "teacher_semester", None
    )

    st.session_state.pop(
        "teacher_course_name", None
    )

    st.session_state["selected_course_details"] = None
    st.session_state["open_data_entry"] = False


def reset_after_semester():

    # Changing Semester resets Course Name

    st.session_state.pop(
        "teacher_course_name", None
    )

    st.session_state["selected_course_details"] = None
    st.session_state["open_data_entry"] = False


def reset_after_course_name():

    # Changing Course Name requires confirmation again.

    st.session_state["selected_course_details"] = None
    st.session_state["open_data_entry"] = False


# ==================================================
# 16. ROLE-BASED DASHBOARD AND COURSE SELECTION
# ==================================================

if not st.session_state.get("logged_in", False):
    st.stop()

# Student accounts must not enter the teacher marks-entry workflow.
if st.session_state.get("user_role") == "Student":

    st.divider()
    st.subheader("Student Dashboard")
    st.success(f"Welcome, {st.session_state['user_name']}")
    st.caption(f"Email: {st.session_state['user_email']}")
    st.info("You are signed in as a student. Teacher course selection and marks-entry tools are not available to student accounts.")
    st.stop()

elif st.session_state.get("user_role") != "Teacher":

    st.error("Your account does not have a valid application role.")
    st.stop()

# ==================================================
# 17. TEACHER DASHBOARD
# ==================================================

if st.session_state["user_role"] == "Teacher":

    st.divider()

    st.subheader("Teacher Dashboard")

    # Retrieve assigned courses

    matching_courses = (
        st.session_state["teacher_courses"].copy()
    )

    # --------------------------------------------------
    # CLEAN COURSE DATA
    # --------------------------------------------------

    columns_to_clean = [
        "course type",
        "semester",
        "course name",
        "course code"
    ]

    for col in columns_to_clean:

        matching_courses[col] = (
            matching_courses[col]
            .astype(str)
            .str.strip()
        )

    # Remove incomplete course records

    matching_courses = matching_courses[
        (matching_courses["course type"] != "")
        & (matching_courses["semester"] != "")
        & (matching_courses["course name"] != "")
        & (matching_courses["course code"] != "")
    ].copy()


    if matching_courses.empty:

        st.error(
            "No complete course information is available "
            "for this teacher. Please check teachers.xlsx."
        )

    else:

        # --------------------------------------------------
        # COURSE DETAILS BOX
        # --------------------------------------------------

        with st.container(border=True):

            st.markdown(
                '<div class="section-title">'
                '📚 COURSE DETAILS'
                '</div>',
                unsafe_allow_html=True
            )

            st.write(
                "Select your assigned course details."
            )


            # ==========================================
            # DROPDOWN 1: COURSE TYPE
            # ==========================================

            course_types = sorted(
                matching_courses["course type"]
                .unique()
                .tolist(),
                key=str.lower
            )

            selected_course_type = st.selectbox(
                "Course Type",
                course_types,
                index=None,
                placeholder="Select Course Type",
                key="teacher_course_type",
                on_change=reset_after_course_type
            )


            # ==========================================
            # DROPDOWN 2: SEMESTER
            # ==========================================

            def semester_sort(value):

                value = str(value).strip()

                match = re.search(r"\d+", value)

                if match:

                    return (
                        0,
                        int(match.group())
                    )

                return (
                    1,
                    value.lower()
                )


            # Initially no Semester is selected

            if selected_course_type is not None:

                type_courses = matching_courses[
                    matching_courses["course type"]
                    == selected_course_type
                ].copy()

                semesters = sorted(
                    type_courses["semester"]
                    .unique()
                    .tolist(),
                    key=semester_sort
                )

            else:

                type_courses = matching_courses.iloc[0:0].copy()
                semesters = []


            selected_semester = st.selectbox(
                "Semester",
                semesters,
                index=None,
                placeholder="Select Semester",
                key="teacher_semester",
                disabled=(selected_course_type is None),
                on_change=reset_after_semester
            )


            # ==========================================
            # DROPDOWN 3: COURSE NAME
            # ==========================================

            if selected_semester is not None:

                semester_courses = type_courses[
                    type_courses["semester"]
                    == selected_semester
                ].copy()

                course_names = sorted(
                    semester_courses["course name"]
                    .unique()
                    .tolist(),
                    key=str.lower
                )

            else:

                semester_courses = matching_courses.iloc[0:0].copy()
                course_names = []


            selected_course_name = st.selectbox(
                "Course Name",
                course_names,
                index=None,
                placeholder="Select Course Name",
                key="teacher_course_name",
                disabled=(selected_semester is None),
                on_change=reset_after_course_name
            )


            # ==========================================
            # AUTOMATIC COURSE CODE
            # ==========================================

            if selected_course_name is not None:

                selected_course = semester_courses[
                    semester_courses["course name"]
                    == selected_course_name
                ].copy()

            else:

                selected_course = semester_courses.iloc[0:0].copy()


            if not selected_course.empty:

                course_codes = (
                    selected_course["course code"]
                    .unique()
                    .tolist()
                )

                if len(course_codes) == 1:

                    selected_course_code = course_codes[0]

                    st.text_input(
                        "Course Code",
                        value=selected_course_code,
                        disabled=True,
                        key=(
                            "teacher_course_code_"
                            + re.sub(
                                r"[^a-zA-Z0-9_]",
                                "_",
                                selected_course_code
                            )
                        )
                    )

                    # Save selected course details

                    st.session_state[
                        "selected_course_details"
                    ] = {

                        "Teacher Name":
                            st.session_state["user_name"],

                        "Email ID":
                            st.session_state["user_email"],

                        "Offering Department":
                            str(
                                selected_course[
                                    "offering department"
                                ].iloc[0]
                            ).strip(),

                        "Course Type":
                            selected_course_type,

                        "Semester":
                            selected_semester,

                        "Course Name":
                            selected_course_name,

                        "Course Code":
                            selected_course_code
                    }

                else:

                    st.session_state[
                        "selected_course_details"
                    ] = None

                    st.warning(
                        "Multiple course codes are associated "
                        "with this course name and semester. "
                        "Please check teachers.xlsx."
                    )

            else:

                # No course selected: keep Course Code blank

                st.text_input(
                    "Course Code",
                    value="",
                    disabled=True,
                    key="teacher_course_code_empty"
                )

                st.session_state[
                    "selected_course_details"
                ] = None


            # ==========================================
            # CONTINUE TO DATA ENTRY
            # ==========================================

            st.divider()

            if st.button(
                "Continue to Data Entry",
                use_container_width=True
            ):

                selected_details = st.session_state.get(
                    "selected_course_details"
                )

                if selected_details:

                    st.session_state["open_data_entry"] = True
                    st.rerun()

                else:

                    st.warning(
                        "Please select valid course details."
                    )
                    

# Do not display assessment tabs until the teacher confirms a valid course.
selected_details = st.session_state.get("selected_course_details")

if not selected_details:
    st.info("Select Course Type, Semester and Course Name, then continue to Data Entry.")
    st.stop()

if not st.session_state.get("open_data_entry", False):
    st.info("Your course is selected. Click Continue to Data Entry to proceed.")
    st.stop()

# Map the selected teacher course to the variable names used by the
# existing assessment and Google Sheets code below.
selected_department = str(selected_details.get("Offering Department", "")).strip()
selected_programme_type = str(selected_details.get("Course Type", "")).strip()
selected_course = str(selected_details.get("Course Name", "")).strip()
course_code = str(selected_details.get("Course Code", "")).strip()

# Build the roster expected by the existing mark-entry functions.
matching_students = students.copy()

# The uploaded student file labels its department field as "subject".
# Filter by that field when an exact department match is available.
# Do not assume the CSV "category" column means UG/PG; it may be a
# reservation/category field, so it is deliberately not used here.
if "subject" in matching_students.columns and selected_department:
    matching_mask = (
        matching_students["subject"].apply(normalise)
        == normalise(selected_department)
    )
    if matching_mask.any():
        matching_students = matching_students.loc[matching_mask].copy()

matching_students = matching_students.rename(columns={
    "admission no": "Admission No",
    "student name": "Student Name"
})

if matching_students.empty:
    st.error("No student records match the selected department and course type. Please check students.csv.")
    st.stop()

if not {"Admission No", "Student Name"}.issubset(matching_students.columns):
    st.error("The student roster does not contain Admission No and Student Name columns.")
    st.stop()

# ==================================================
# 16. LOGGED-IN USER PAGE
# ==================================================

if st.session_state["logged_in"]:

    # --------------------------------------------------
    # TOP-RIGHT LOGOUT BUTTON
    # --------------------------------------------------

   

    st.success(
        f"Welcome, {st.session_state['user_name']}"
    )

    st.caption(
        f"Role: {st.session_state['user_role']}"
    )
    # =========================================================
# AUTOMATIC MAXIMUM MARK DETECTION
# =========================================================

def extract_maximum_from_heading(column_name):

    """
    Extract the maximum mark from headings such as:

    Grade/15
    Grade/20
    Grade/25
    Marks/10
    Score/50
    """

    heading = clean_text(column_name)

    match = re.search(
        r"/\s*(\d+(?:\.\d+)?)\s*$",
        heading
    )

    if match:

        maximum = float(match.group(1))

        if maximum > 0:
            return maximum

    return None


def find_maximum_mark_column(df, obtained_column=None):

    """
    Find a separate column that explicitly contains maximum marks.
    """

    possible_names = [

        "Maximum CO Mark",
        "Max CO Mark",
        "Maximum CO",
        "Max CO",
        "Maximum Marks",
        "Maximum Mark",
        "Max Marks",
        "Max Mark",
        "Maximum Score",
        "Max Score",
        "Points Possible",
        "Possible Points",
        "Maximum Points",
        "Maximum Grade",
        "Grade Maximum",
        "Grade Out Of",
        "Marks Out Of",
        "Out Of"
    ]

    found = find_column(df, possible_names)

    if found and found != obtained_column:
        return found

    return None


def find_total_mark_table_value(dataframes):

    """
    Search other worksheets or separate tables for a maximum-mark value.

    Recognised labels include:
    Maximum Marks
    Maximum Mark
    Max Marks
    Max CO Mark
    Total Maximum Marks
    """

    preferred_labels = {
        "maximummarks",
        "maximummark",
        "maxmarks",
        "maxmark",
        "maximumcomark",
        "maxcomark",
        "totalmaximummarks",
        "totalmaximummark",
        "maximumscore",
        "maxscore",
        "pointspossible",
        "possiblepoints",
        "maximumpoints"
    }

    secondary_labels = {
        "totalmarks",
        "totalmark"
    }

    preferred_values = []
    secondary_values = []

    for df in dataframes:

        if df is None or df.empty:
            continue

        values = df.fillna("").astype(str)

        for row_index in range(len(values)):

            for col_index in range(len(values.columns)):

                cell_value = normalise(
                    values.iat[row_index, col_index]
                )

                if (
                    cell_value not in preferred_labels
                    and cell_value not in secondary_labels
                ):
                    continue

                found_values = []

                # Check cells immediately to the right.
                for offset in range(1, 4):

                    next_col = col_index + offset

                    if next_col < len(values.columns):

                        number = pd.to_numeric(
                            values.iat[row_index, next_col],
                            errors="coerce"
                        )

                        if pd.notna(number) and number > 0:
                            found_values.append(float(number))

                # Check cells immediately below.
                for offset in range(1, 4):

                    next_row = row_index + offset

                    if next_row < len(values):

                        number = pd.to_numeric(
                            values.iat[next_row, col_index],
                            errors="coerce"
                        )

                        if pd.notna(number) and number > 0:
                            found_values.append(float(number))

                if found_values:

                    if cell_value in preferred_labels:
                        preferred_values.extend(found_values)
                    else:
                        secondary_values.extend(found_values)

    if preferred_values:
        return preferred_values[0]

    if secondary_values:
        return secondary_values[0]

    return None


def get_upload_maximum_marks(
    uploaded_df,
    obtained_column,
    other_sheets=None
):

    """
    Determine maximum marks using this priority:

    1. Explicit maximum-mark column.
    2. Maximum mark in the obtained-mark heading, e.g. Grade/15.
    3. Separate maximum-mark table or worksheet.

    Returns a Series containing the maximum mark for each student.
    """

    other_sheets = other_sheets or []

    # -----------------------------------------------------
    # METHOD 1: EXPLICIT MAXIMUM MARK COLUMN
    # -----------------------------------------------------

    maximum_column = find_maximum_mark_column(
        uploaded_df,
        obtained_column
    )

    if maximum_column:

        maximum_values = pd.to_numeric(
            uploaded_df[maximum_column].astype(str).str.replace(
                ",",
                "",
                regex=False
            ),
            errors="coerce"
        )

        if maximum_values.notna().any():

            return maximum_values, (
                f"Maximum marks detected from column: {maximum_column}"
            )

    # -----------------------------------------------------
    # METHOD 2: MAXIMUM MARK IN COLUMN HEADING
    # -----------------------------------------------------

    heading_maximum = extract_maximum_from_heading(
        obtained_column
    )

    if heading_maximum is not None:

        maximum_values = pd.Series(
            [heading_maximum] * len(uploaded_df),
            index=uploaded_df.index,
            dtype=float
        )

        return maximum_values, (
            f"Maximum marks detected automatically from heading "
            f"'{obtained_column}': {heading_maximum}"
        )

    # -----------------------------------------------------
    # METHOD 3: SEPARATE TOTAL-MARK TABLE
    # -----------------------------------------------------

    table_maximum = find_total_mark_table_value(
        other_sheets
    )

    if table_maximum is not None:

        maximum_values = pd.Series(
            [table_maximum] * len(uploaded_df),
            index=uploaded_df.index,
            dtype=float
        )

        return maximum_values, (
            f"Maximum marks detected from the total-mark table: "
            f"{table_maximum}"
        )

    return None, (
        "Maximum marks could not be identified. The uploaded file "
        "must contain a heading such as Grade/15, a maximum-mark "
        "column, or a separate maximum-mark table."
    )
    # =========================================================
# GOOGLE SHEETS FUNCTIONS
# =========================================================

def check_google_sheets_duplicates(department, values):

    try:

        apps_script_url = st.secrets.get("apps_script_url", "")

        if not apps_script_url:
            return "error", "Google Sheets URL is missing from Streamlit Secrets."

        payload = {
            "action": "check_duplicates",
            "department": department,
            "values": values
        }

        data = json.dumps(payload).encode("utf-8")

        request = urllib.request.Request(
            apps_script_url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))

        return (
            result.get("status", "error"),
            result.get("message", "Duplicate check failed.")
        )

    except Exception as e:

        return "error", str(e)


def upload_to_google_sheets(department, values, is_edit=False):

    try:

        apps_script_url = st.secrets.get("apps_script_url", "")

        if not apps_script_url:
            return False, "Google Sheets URL is missing from Streamlit Secrets."

        payload = {
            "action": "save",
            "department": department,
            "values": values,
            "is_edit": is_edit
        }

        data = json.dumps(payload).encode("utf-8")

        request = urllib.request.Request(
            apps_script_url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))

        if result.get("status") == "success":

            return True, result.get(
                "message",
                "Google Sheets updated successfully!"
            )

        return False, result.get(
            "message",
            "Google Sheets upload failed."
        )

    except Exception as e:

        return False, str(e)


# ---------------------------------------------------------
# FETCH ASSESSMENT RECORDS FROM GOOGLE SHEETS
# ---------------------------------------------------------

def fetch_course_assessments(program, course_code, course_name):

    try:

        apps_script_url = st.secrets.get("apps_script_url", "")

        if not apps_script_url:
            return False, "Google Sheets URL is missing from Streamlit Secrets.", []

        payload = {
            "action": "fetch_assessments",
            "program": program,
            "course_code": course_code,
            "course_name": course_name
        }

        data = json.dumps(payload).encode("utf-8")

        request = urllib.request.Request(
            apps_script_url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))

        if result.get("status") == "success":

            return (
                True,
                result.get("message", "Records loaded successfully."),
                result.get("records", [])
            )

        return (
            False,
            result.get("message", "Unable to fetch records."),
            []
        )

    except Exception as e:

        return False, str(e), []


# ---------------------------------------------------------
# UPDATE ASSESSMENT RECORDS IN GOOGLE SHEETS
# ---------------------------------------------------------

def update_course_assessments(updates):

    try:

        apps_script_url = st.secrets.get("apps_script_url", "")

        if not apps_script_url:
            return False, "Google Sheets URL is missing from Streamlit Secrets."

        payload = {
            "action": "update_assessments",
            "updates": updates
        }

        data = json.dumps(payload).encode("utf-8")

        request = urllib.request.Request(
            apps_script_url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))

        if result.get("status") == "success":

            return True, result.get(
                "message",
                "Assessment records updated successfully."
            )

        return False, result.get(
            "message",
            "Assessment update failed."
        )

    except Exception as e:

        return False, str(e)


# =========================================================
# GENERATE ASSESSMENT ID
# =========================================================

def generate_assessment_id(
    assessment_type,
    assessment_date,
    co,
    component_type
):

    assessment_codes = {
        "PA1": "P1",
        "PA2": "P2",
        "LE": "LE",
        "LM": "LM",
        "ND": "ND"
    }

    component_codes = {
        "Theory": "T",
        "Practical": "P",
        "Project": "R",
        "Viva": "V",
        "Internship": "I"
    }

    assessment_code = assessment_codes.get(assessment_type)
    component_code = component_codes.get(component_type)

    if not assessment_code or not component_code:

        raise ValueError(
            "Assessment ID cannot be generated for this assessment "
            "or component type."
        )

    date_code = assessment_date.strftime("%d%m%y")

    return f"{assessment_code}{date_code}{co}{component_code}"




# =========================================================
# COURSE CODE LOOKUP
# =========================================================

def get_course_code(
    course_lookup,
    department,
    programme_type,
    course_title
):

    title_key = normalise(course_title)
    type_key = normalise(programme_type)

    candidates = course_lookup[
        course_lookup["_title_key"] == title_key
    ].copy()

    if candidates.empty:

        return "", (
            "No matching course title was found in either Excel file."
        )

    type_matches = candidates[
        candidates["_type_key"] == type_key
    ]

    if not type_matches.empty:
        candidates = type_matches

    def base_department(value):

        key = department_key(value)
        key = key.replace("sf", "")

        return key

    candidates["_base_department_key"] = (
        candidates["Department"].apply(base_department)
    )

    wanted_department = base_department(department)

    dept_matches = candidates[
        candidates["_base_department_key"] == wanted_department
    ]

    if not dept_matches.empty:
        candidates = dept_matches

    codes = sorted({
        clean_text(value)
        for value in candidates["Course Code"].tolist()
        if clean_text(value)
    })

    if len(codes) == 1:
        return codes[0], ""

    if len(codes) > 1:

        exact_type = candidates[
            candidates["_type_key"] == type_key
        ]

        exact_codes = sorted({
            clean_text(value)
            for value in exact_type["Course Code"].tolist()
            if clean_text(value)
        })

        if len(exact_codes) == 1:
            return exact_codes[0], ""

        return "", (
            "More than one different course code matches this title. "
            "The code is left blank to avoid displaying an incorrect code."
        )

    return "", "No course code is available for this course."


# =========================================================
# DIRECT ENTRY FUNCTIONS
# =========================================================

def make_entry_columns(selected_cos):

    columns = {
        "Admission No": st.column_config.TextColumn(
            "Admission No",
            disabled=True,
            width="medium"
        ),
        "Student Name": st.column_config.TextColumn(
            "Student Name",
            disabled=True,
            width="large"
        )
    }

    for co in selected_cos:

        columns[f"{co} Mark Obtained"] = (
            st.column_config.NumberColumn(
                f"{co} Mark Obtained",
                min_value=0.0,
                step=0.5,
                format="%.2f"
            )
        )

        columns[f"{co} Maximum Mark"] = (
            st.column_config.NumberColumn(
                f"{co} Maximum Mark",
                min_value=0.0,
                step=0.5,
                format="%.2f"
            )
        )

    return columns


def make_blank_entry(
    student_df,
    selected_cos,
    co_max_marks=None
):

    co_max_marks = co_max_marks or {}

    result = student_df[
        ["Admission No", "Student Name"]
    ].copy()

    for co in selected_cos:

        result[f"{co} Mark Obtained"] = 0.0

        result[f"{co} Maximum Mark"] = float(
            co_max_marks.get(co, 0.0)
        )

    return result


# =========================================================
# FINAL SUBMITTED TABLE - DISPLAY ONLY
# =========================================================

def show_final_report(report_key):

    if report_key not in st.session_state:
        return

    report_df = st.session_state[report_key].copy()

    st.markdown("### Final Submitted Table")

    st.caption(
        "The submitted student marks are displayed below. "
        "The records are saved in Google Sheets."
    )

    st.dataframe(
        report_df,
        use_container_width=True,
        hide_index=True
    )


# =========================================================
# PROCESS CLASSROOM / MOODLE UPLOAD
# =========================================================

def process_marks_upload(
    uploaded_file,
    roster,
    assessment_date
):

    other_sheets = []

    # -----------------------------------------------------
    # READ CSV OR EXCEL FILE
    # -----------------------------------------------------

    if uploaded_file.name.lower().endswith(".csv"):

        uploaded_df = pd.read_csv(
            uploaded_file,
            dtype=str,
            encoding="utf-8-sig"
        )

        other_sheets = [uploaded_df.copy()]

    else:

        excel_sheets = pd.read_excel(
            uploaded_file,
            sheet_name=None,
            dtype=str
        )

        if not excel_sheets:
            raise ValueError("The uploaded Excel file is empty.")

        # Find the sheet containing student marks.
        uploaded_df = None

        for sheet_name, sheet_df in excel_sheets.items():

            if sheet_df.empty:
                continue

            sheet_df.columns = [
                clean_text(col) or "Unnamed Column"
                for col in sheet_df.columns
            ]

            possible_email = find_column(sheet_df, [
                "Email",
                "Email Address",
                "Student Email",
                "User Email",
                "Email ID",
                "E-mail",
                "E-mail Address"
            ])

            possible_obtained = find_column(sheet_df, [
                "Obtained CO",
                "Obtained Marks",
                "Marks Obtained",
                "Grade",
                "Score",
                "Points Earned",
                "Earned Points",
                "Marks"
            ])

            if possible_obtained is None:

                possible_obtained = next(
                    (
                        col for col in sheet_df.columns
                        if extract_maximum_from_heading(col) is not None
                    ),
                    None
                )

            if possible_email and possible_obtained:

                uploaded_df = sheet_df.copy()
                break

        if uploaded_df is None:

            uploaded_df = list(excel_sheets.values())[0].copy()

            uploaded_df.columns = [
                clean_text(col) or "Unnamed Column"
                for col in uploaded_df.columns
            ]

        other_sheets = [
            sheet.copy()
            for sheet in excel_sheets.values()
            if sheet is not None and not sheet.empty
        ]

    if uploaded_df.empty:

        raise ValueError(
            "The uploaded file contains no student records."
        )

    # -----------------------------------------------------
    # MAKE COLUMN NAMES UNIQUE
    # -----------------------------------------------------

    unique_names = []
    used_names = {}

    for original_name in uploaded_df.columns:

        base_name = clean_text(original_name) or "Unnamed Column"

        count = used_names.get(base_name, 0)
        used_names[base_name] = count + 1

        unique_names.append(
            base_name if count == 0 else f"{base_name}.{count}"
        )

    uploaded_df.columns = unique_names

    # -----------------------------------------------------
    # FIND EMAIL COLUMN
    # -----------------------------------------------------

    email_col = find_column(uploaded_df, [
        "Email",
        "Email Address",
        "Student Email",
        "User Email",
        "Email ID",
        "E-mail",
        "E-mail Address"
    ])

    if email_col is None:

        raise ValueError(
            "Email Address column was not found in the uploaded file."
        )

    # -----------------------------------------------------
    # FIND OBTAINED MARK COLUMN
    # -----------------------------------------------------

    obtained_col = find_column(uploaded_df, [
        "Obtained CO",
        "Obtained Marks",
        "Marks Obtained",
        "Grade",
        "Score",
        "Points Earned",
        "Earned Points",
        "Marks",
        "Grade/10",
        "Grade/15",
        "Grade/15.00",
        "Grade/20"
    ])

    # Also support headings such as Grade/25, Grade/30, etc.
    if obtained_col is None:

        for column in uploaded_df.columns:

            if extract_maximum_from_heading(column) is not None:

                obtained_col = column
                break

    if obtained_col is None:

        raise ValueError(
            "Obtained CO / Grade / Score column was not found."
        )

    # -----------------------------------------------------
    # DETECT MAXIMUM MARK AUTOMATICALLY
    # -----------------------------------------------------

    maximum_values, maximum_message = get_upload_maximum_marks(
        uploaded_df,
        obtained_col,
        other_sheets
    )

    if maximum_values is None:

        raise ValueError(maximum_message)

    # -----------------------------------------------------
    # PREPARE ROSTER
    # -----------------------------------------------------

    roster = roster[
        ["Admission No", "Student Name"]
    ].copy()

    roster["Admission No"] = roster[
        "Admission No"
    ].apply(clean_text)

    roster["_admission_key"] = roster[
        "Admission No"
    ].apply(normalise)

    roster_keys = set(
        roster["_admission_key"].dropna().astype(str)
    )

    # -----------------------------------------------------
    # EXTRACT ADMISSION NUMBER FROM EMAIL
    # -----------------------------------------------------

    def extract_admission_number(email_value):

        email_text = clean_text(email_value)

        local_part = email_text.split("@", 1)[0]

        digit_groups = re.findall(r"(\d+)", local_part)

        if not digit_groups:
            return ""

        for candidate in reversed(digit_groups):

            if normalise(candidate) in roster_keys:
                return candidate

        return digit_groups[-1]

    processed = uploaded_df.copy()

    processed["_admission_number"] = processed[
        email_col
    ].apply(extract_admission_number)

    processed["_admission_key"] = processed[
        "_admission_number"
    ].apply(normalise)

    name_map = dict(zip(
        roster["_admission_key"],
        roster["Student Name"]
    ))

    admission_map = dict(zip(
        roster["_admission_key"],
        roster["Admission No"]
    ))

    # -----------------------------------------------------
    # CONVERT OBTAINED AND MAXIMUM MARKS
    # -----------------------------------------------------

    obtained_values = pd.to_numeric(
        processed[obtained_col].astype(str).str.replace(
            ",",
            "",
            regex=False
        ),
        errors="coerce"
    )

    maximum_values = pd.to_numeric(
        maximum_values,
        errors="coerce"
    )

    result = pd.DataFrame({

        "Admission No": processed["_admission_key"].map(
            admission_map
        ).fillna(processed["_admission_number"]),

        "Student Name": processed["_admission_key"].map(
            name_map
        ).fillna(""),

        "Obtained CO": obtained_values,

        "Max CO": maximum_values,

        "Date": assessment_date.strftime("%d/%m/%Y")
    })

    result = result.reset_index(drop=True)

    # Store the detection explanation for display.
    result.attrs["maximum_message"] = maximum_message

    return result



# =========================================================
# CREATE TWO TABS
# =========================================================

tab_data_entry, tab_edit_assessment = st.tabs([
    "Mark Entry",
    "Edit score"
])


# =========================================================
# TAB 1 - MARK ENTRY
# =========================================================

with tab_data_entry:

    st.divider()

    st.subheader("Assessment and Data Entry")

    a1, a2, a3, a4 = st.columns([1.0, 1.25, 1.35, 1.45])

    with a1:

        assessment_type = st.selectbox(
            "Assessment Type",
            options=[""] + ASSESSMENT_TYPES,
            index=0,
            format_func=lambda x: (
                "Select Assessment" if x == "" else x
            ),
            key="assessment_type_v3"
        )

    with a2:

        selected_assessment_date = st.date_input(
            "Assessment Date",
            value=date.today(),
            format="DD/MM/YYYY",
            key="assessment_date_v3"
        )

    with a3:

        course_component = st.selectbox(
            "Component Type",
            options=[""] + COMPONENT_TYPES,
            index=0,
            format_func=lambda x: (
                "Select Component" if x == "" else x
            ),
            key="component_type_v3"
        )

    with a4:

        entry_method = st.selectbox(
            "Data Entry Method",
            options=[
                "",
                "Direct Entry",
                "Google Classroom",
                "Moodle"
            ],
            index=0,
            format_func=lambda x: (
                "Select Entry Method" if x == "" else x
            ),
            key="entry_method_v4"
        )


    # -----------------------------------------------------
    # INITIALISE SETTINGS
    # -----------------------------------------------------

    selected_cos = []
    co_max_marks = {}
    number_of_cos = None
    upload_selected_co = None


    # -----------------------------------------------------
    # DIRECT ENTRY SETTINGS
    # -----------------------------------------------------

    if entry_method == "Direct Entry":

        st.markdown("#### Direct Entry Settings")

        d1, d2 = st.columns([1, 2])

        with d1:

            number_of_cos = st.number_input(
                "Number of COs in course",
                min_value=1,
                max_value=20,
                value=4,
                step=1,
                key="number_of_cos_v3"
            )

        available_cos = [
            f"CO{i}"
            for i in range(1, int(number_of_cos) + 1)
        ]

        with d2:

            selected_cos = st.multiselect(
                "Select COs in assessment",
                options=available_cos,
                default=[],
                placeholder="Select one or more COs",
                key=(
                    f"selected_cos_v3_{normalise(selected_course)}_"
                    f"{normalise(assessment_type)}"
                )
            )

        if selected_cos:

            st.write("Maximum mark for each selected CO")

            max_mark_columns = st.columns(
                min(len(selected_cos), 5)
            )

            for index, co in enumerate(selected_cos):

                with max_mark_columns[index % len(max_mark_columns)]:

                    co_max_marks[co] = st.number_input(
                        f"{co} Maximum Mark",
                        min_value=0.0,
                        value=0.0,
                        step=0.5,
                        format="%.2f",
                        key=(
                            f"direct_max_mark_{normalise(selected_course)}_"
                            f"{normalise(assessment_type)}_{co}"
                        )
                    )


    # -----------------------------------------------------
    # CLASSROOM / MOODLE SETTINGS
    # -----------------------------------------------------

    elif entry_method in ["Google Classroom", "Moodle"]:

        upload_selected_co = st.selectbox(
            "Select CO in assessment",
            options=[
                f"CO{i}" for i in range(1, 21)
            ],
            index=0,
            key=(
                f"upload_selected_co_{normalise(selected_course)}_"
                f"{normalise(assessment_type)}_"
                f"{entry_method.lower().replace(' ', '_')}"
            )
        )


    # -----------------------------------------------------
    # SESSION CONTEXT
    # -----------------------------------------------------

    base_context = "_".join([
        normalise(selected_department),
        normalise(selected_programme_type),
        normalise(selected_course),
        normalise(assessment_type),
        selected_assessment_date.strftime("%Y%m%d"),
        normalise(course_component),
        normalise(entry_method),
        normalise(upload_selected_co or "")
    ])


    # =====================================================
    # DIRECT ENTRY
    # =====================================================

    if not entry_method:

        st.info("Please select a Data Entry Method.")

    elif entry_method == "Direct Entry":

        st.markdown("#### Direct Entry")

        direct_context = "_".join([
            base_context,
            "direct"
        ])

        direct_submission_key = (
            f"direct_submitted_{direct_context}"
        )

        direct_report_key = (
            f"direct_report_{direct_context}"
        )

        direct_table_key = (
            f"direct_marks_{direct_context}"
        )

        direct_edit_mode_key = (
            f"direct_edit_mode_{direct_context}"
        )

        is_direct_submitted = st.session_state.get(
            direct_submission_key,
            False
        )

        if not selected_course:

            st.info(
                "Please select a Department, Programme Type and Course."
            )

        elif not assessment_type:

            st.info("Please select an Assessment Type.")

        elif not course_component:

            st.info("Please select a Component Type.")

        elif not selected_cos:

            st.info("Please select at least one CO.")

        elif any(
            float(co_max_marks.get(co, 0.0)) <= 0
            for co in selected_cos
        ):

            st.warning(
                "Enter a maximum mark greater than zero for every selected CO."
            )

        else:

            selected_student_rows = matching_students[
                ["Admission No", "Student Name"]
            ].drop_duplicates().reset_index(drop=True)

            if selected_student_rows.empty:

                st.warning(
                    "No students were found for this course in CSV-4."
                )

            else:

                st.write(
                    "Enter the marks obtained for each student. "
                    "The maximum marks are initially taken from the settings "
                    "above, but you can change the maximum mark for an "
                    "individual student in the table."
                )

                if direct_table_key not in st.session_state:

                    st.session_state[direct_table_key] = make_blank_entry(
                        selected_student_rows,
                        selected_cos,
                        co_max_marks
                    )

                current_entry = st.session_state[
                    direct_table_key
                ].copy()

                expected_columns = (
                    ["Admission No", "Student Name"]
                    + [
                        col
                        for co in selected_cos
                        for col in (
                            f"{co} Mark Obtained",
                            f"{co} Maximum Mark"
                        )
                    ]
                )

                if (
                    list(current_entry.columns) != expected_columns
                    or len(current_entry) != len(selected_student_rows)
                ):

                    rebuilt = make_blank_entry(
                        selected_student_rows,
                        selected_cos,
                        co_max_marks
                    )

                    for col in expected_columns:

                        if col in current_entry.columns:

                            old_values = current_entry[col].tolist()

                            for row_index in range(
                                min(len(old_values), len(rebuilt))
                            ):

                                rebuilt.at[row_index, col] = (
                                    old_values[row_index]
                                )

                    st.session_state[direct_table_key] = rebuilt

                edited_marks = st.data_editor(
                    st.session_state[direct_table_key],
                    use_container_width=True,
                    hide_index=True,
                    num_rows="fixed",
                    column_config=make_entry_columns(selected_cos),
                    disabled=is_direct_submitted,
                    key=f"direct_marks_editor_{direct_context}"
                )

                st.session_state[direct_table_key] = (
                    edited_marks.copy()
                )

                # -----------------------------------------
                # VALIDATE DIRECT ENTRY MARKS
                # -----------------------------------------

                invalid_rows = []
                invalid_max_rows = []

                for co in selected_cos:

                    obtained_col = f"{co} Mark Obtained"
                    maximum_col = f"{co} Maximum Mark"

                    obtained_values = pd.to_numeric(
                        edited_marks[obtained_col],
                        errors="coerce"
                    )

                    maximum_values = pd.to_numeric(
                        edited_marks[maximum_col],
                        errors="coerce"
                    )

                    invalid_max = (
                        maximum_values.isna()
                        | (maximum_values <= 0)
                    )

                    invalid = (
                        obtained_values.isna()
                        | (obtained_values < 0)
                        | (obtained_values > maximum_values)
                    )

                    if invalid_max.any():

                        invalid_max_rows.extend(
                            edited_marks.loc[
                                invalid_max,
                                "Admission No"
                            ].astype(str).tolist()
                        )

                    if invalid.any():

                        invalid_rows.extend(
                            edited_marks.loc[
                                invalid,
                                "Admission No"
                            ].astype(str).tolist()
                        )

                if invalid_max_rows:

                    st.error(
                        "Maximum marks must be greater than zero. "
                        "Please correct: "
                        + ", ".join(sorted(set(invalid_max_rows)))
                    )

                if invalid_rows:

                    st.error(
                        "Obtained marks cannot be negative or greater than "
                        "the individual maximum mark. Please correct: "
                        + ", ".join(sorted(set(invalid_rows)))
                    )

                # -----------------------------------------
                # SUBMIT DIRECT ENTRY
                # -----------------------------------------

                if not is_direct_submitted:

                    if st.button(
                        "Submit",
                        key=f"direct_submit_button_{direct_context}"
                    ):

                        if invalid_rows or invalid_max_rows:

                            st.error(
                                "Please correct invalid marks before submitting."
                            )

                        else:

                            date_text = selected_assessment_date.strftime(
                                "%d/%m/%Y"
                            )

                            report_rows = []

                            for _, student_row in edited_marks.iterrows():

                                for co in selected_cos:

                                    report_rows.append({

                                        "Admission No": student_row[
                                            "Admission No"
                                        ],

                                        "Student Name": student_row[
                                            "Student Name"
                                        ],

                                        "Program": selected_programme_type,

                                        "Course Code": course_code,

                                        "Course Name": selected_course,

                                        "Component Type": course_component,

                                        "Assessment Type": assessment_type,

                                        "Assessment Date": date_text,

                                        "CO Mark Obtained": float(
                                            student_row[
                                                f"{co} Mark Obtained"
                                            ]
                                        ),

                                        "CO Maximum Mark": float(
                                            student_row[
                                                f"{co} Maximum Mark"
                                            ]
                                        )
                                    })

                            report_df = pd.DataFrame(report_rows)

                            try:

                                google_sheet_values = []

                                for _, student_row in edited_marks.iterrows():

                                    for co in selected_cos:

                                        assessment_id = generate_assessment_id(
                                            assessment_type,
                                            selected_assessment_date,
                                            co,
                                            course_component
                                        )

                                        google_sheet_values.append([

                                            str(
                                                student_row["Admission No"]
                                            ),

                                            str(
                                                student_row["Student Name"]
                                            ),

                                            str(selected_programme_type),

                                            str(course_code),

                                            str(selected_course),

                                            assessment_id,

                                            float(
                                                student_row[
                                                    f"{co} Mark Obtained"
                                                ]
                                            ),

                                            float(
                                                student_row[
                                                    f"{co} Maximum Mark"
                                                ]
                                            ),

                                            "",

                                            "Pending"
                                        ])

                                is_edit = st.session_state.get(
                                    direct_edit_mode_key,
                                    False
                                )

                                if not is_edit:

                                    duplicate_status, duplicate_message = (
                                        check_google_sheets_duplicates(
                                            selected_department,
                                            google_sheet_values
                                        )
                                    )

                                    if duplicate_status == "duplicate":

                                        st.warning(
                                            "This data has already been "
                                            "recorded for this assessment "
                                            "and date. Please check the "
                                            "existing record."
                                        )

                                    elif duplicate_status != "clear":

                                        st.error(
                                            "Duplicate check failed: "
                                            f"{duplicate_message}"
                                        )

                                    else:

                                        success, message = upload_to_google_sheets(
                                            selected_department,
                                            google_sheet_values,
                                            is_edit=is_edit
                                        )

                                        if success:

                                            st.session_state[
                                                direct_report_key
                                            ] = report_df

                                            st.session_state[
                                                "_google_sheet_upload_status"
                                            ] = (
                                                True,
                                                message
                                            )

                                            st.session_state[
                                                direct_submission_key
                                            ] = True

                                            st.session_state[
                                                direct_edit_mode_key
                                            ] = False

                                            st.rerun()

                                        else:

                                            st.error(
                                                f"Google Sheets upload failed: {message}"
                                            )

                                else:

                                    success, message = upload_to_google_sheets(
                                        selected_department,
                                        google_sheet_values,
                                        is_edit=True
                                    )

                                    if success:

                                        st.session_state[
                                            direct_report_key
                                        ] = report_df

                                        st.session_state[
                                            "_google_sheet_upload_status"
                                        ] = (
                                            True,
                                            message
                                        )

                                        st.session_state[
                                            direct_submission_key
                                        ] = True

                                        st.session_state[
                                            direct_edit_mode_key
                                        ] = False

                                        st.rerun()

                                    else:

                                        st.error(
                                            f"Google Sheets upload failed: {message}"
                                        )

                            except Exception as e:

                                st.error(
                                    f"Submission failed: {str(e)}"
                                )

                # -----------------------------------------
                # AFTER SUBMISSION
                # -----------------------------------------

                if is_direct_submitted:

                    show_final_report(direct_report_key)

                    if st.button(
                        "Edit CO Table",
                        key=f"direct_edit_co_{direct_context}"
                    ):

                        st.session_state[
                            direct_edit_mode_key
                        ] = True

                        st.session_state[
                            direct_submission_key
                        ] = False

                        st.rerun()


    # =====================================================
    # GOOGLE CLASSROOM / MOODLE UPLOAD
    # =====================================================

    elif entry_method in ["Google Classroom", "Moodle"]:

        st.markdown(f"#### {entry_method} Data Upload")

        upload_context = "_".join([
            base_context,
            normalise(entry_method),
            normalise(upload_selected_co or "")
        ])

        upload_submission_key = (
            f"upload_submitted_{upload_context}"
        )

        upload_report_key = (
            f"upload_report_{upload_context}"
        )

        upload_data_key = (
            f"upload_processed_data_{upload_context}"
        )

        is_upload_submitted = st.session_state.get(
            upload_submission_key,
            False
        )

        if not selected_course:

            st.info(
                "Please select a Department, Programme Type and Course "
                "before uploading."
            )

        elif not assessment_type:

            st.info(
                "Please select an Assessment Type before uploading."
            )

        elif not course_component:

            st.info(
                "Please select a Component Type before uploading."
            )

        elif not upload_selected_co:

            st.info("Please select a CO before uploading.")

        else:

            uploaded_file = st.file_uploader(
                f"Upload {entry_method} marks file",
                type=["csv", "xlsx"],
                key=f"upload_file_{upload_context}",
                disabled=is_upload_submitted
            )

            if uploaded_file is not None and not is_upload_submitted:

                try:

                    upload_fingerprint = (
                        uploaded_file.name,
                        uploaded_file.size
                    )

                    fingerprint_key = (
                        f"{upload_data_key}_fingerprint"
                    )

                    if (
                        st.session_state.get(fingerprint_key)
                        != upload_fingerprint
                    ):

                        uploaded_file.seek(0)

                        processed_upload = process_marks_upload(
                            uploaded_file,
                            matching_students,
                            selected_assessment_date
                        )

                        maximum_message = processed_upload.attrs.get(
                            "maximum_message",
                            "Maximum marks detected."
                        )

                        st.session_state[upload_data_key] = (
                            processed_upload.copy()
                        )

                        st.session_state[
                            f"{upload_data_key}_filename"
                        ] = uploaded_file.name

                        st.session_state[
                            f"{upload_data_key}_maximum_message"
                        ] = maximum_message

                        st.session_state[fingerprint_key] = (
                            upload_fingerprint
                        )

                        st.success(
                            f"{entry_method} file uploaded and processed successfully."
                        )

                        st.info(maximum_message)

                except Exception as exc:

                    st.error(
                        f"Unable to process the uploaded file: {exc}"
                    )

            if upload_data_key in st.session_state:

                processed_result = st.session_state[
                    upload_data_key
                ].copy()

                uploaded_filename = st.session_state.get(
                    f"{upload_data_key}_filename",
                    "uploaded_file"
                )

                maximum_message = st.session_state.get(
                    f"{upload_data_key}_maximum_message",
                    "Maximum marks detected automatically."
                )

                st.info(maximum_message)

                st.metric(
                    "Number of uploaded records",
                    len(processed_result)
                )

                unmatched_count = int(
                    (
                        processed_result["Student Name"]
                        .astype(str)
                        .str.strip() == ""
                    ).sum()
                )

                if unmatched_count:

                    st.warning(
                        f"{unmatched_count} record(s) could not be matched "
                        "with CSV-4. Please check the admission numbers."
                    )

                if not is_upload_submitted:

                    st.subheader("Processed Student Details")

                    upload_editor_key = (
                        f"upload_processed_editor_{upload_context}"
                    )

                    processed_result = st.data_editor(
                        processed_result,
                        use_container_width=True,
                        hide_index=True,
                        num_rows="fixed",
                        key=upload_editor_key,
                        column_config={

                            "Admission No": st.column_config.TextColumn(
                                "Admission No"
                            ),

                            "Student Name": st.column_config.TextColumn(
                                "Student Name"
                            ),

                            "Obtained CO": st.column_config.NumberColumn(
                                "Obtained CO",
                                format="%.2f",
                                min_value=0
                            ),

                            "Max CO": st.column_config.NumberColumn(
                                "Max CO",
                                format="%.2f",
                                min_value=0,
                                disabled=True
                            ),

                            "Date": st.column_config.TextColumn(
                                "Date",
                                disabled=True
                            )
                        }
                    )

                    st.session_state[upload_data_key] = (
                        processed_result.copy()
                    )

                    if st.button(
                        "Submit",
                        key=f"upload_submit_button_{upload_context}"
                    ):

                        obtained_values = pd.to_numeric(
                            processed_result["Obtained CO"],
                            errors="coerce"
                        )

                        maximum_values = pd.to_numeric(
                            processed_result["Max CO"],
                            errors="coerce"
                        )

                        if obtained_values.isna().any():

                            st.error(
                                "Please correct missing or invalid obtained marks "
                                "before submitting."
                            )

                        elif maximum_values.isna().any() or (
                            maximum_values <= 0
                        ).any():

                            st.error(
                                "Maximum marks are missing or invalid. "
                                "Please check the uploaded file."
                            )

                        elif (
                            (obtained_values < 0).any()
                            or (obtained_values > maximum_values).any()
                        ):

                            st.error(
                                "Obtained marks cannot be negative or greater "
                                "than the automatically detected maximum mark."
                            )

                        else:

                            date_text = selected_assessment_date.strftime(
                                "%d/%m/%Y"
                            )

                            report_df = pd.DataFrame({

                                "Admission No": processed_result[
                                    "Admission No"
                                ],

                                "Student Name": processed_result[
                                    "Student Name"
                                ],

                                "Program": selected_programme_type,

                                "Course Code": course_code,

                                "Course Name": selected_course,

                                "Component Type": course_component,

                                "Assessment Type": assessment_type,

                                "Assessment Date": date_text,

                                "CO Mark Obtained": obtained_values,

                                "CO Maximum Mark": maximum_values
                            })

                            try:

                                assessment_id = generate_assessment_id(
                                    assessment_type,
                                    selected_assessment_date,
                                    upload_selected_co,
                                    course_component
                                )

                                google_sheet_values = []

                                for _, row in report_df.iterrows():

                                    google_sheet_values.append([

                                        str(row["Admission No"]),

                                        str(row["Student Name"]),

                                        str(row["Program"]),

                                        str(row["Course Code"]),

                                        str(row["Course Name"]),

                                        assessment_id,

                                        float(row["CO Mark Obtained"]),

                                        float(row["CO Maximum Mark"]),

                                        "",

                                        "Pending"
                                    ])

                                duplicate_status, duplicate_message = (
                                    check_google_sheets_duplicates(
                                        selected_department,
                                        google_sheet_values
                                    )
                                )

                                if duplicate_status == "duplicate":

                                    st.warning(
                                        "This data has already been "
                                        "recorded for this assessment "
                                        "and date. Please check the "
                                        "existing record."
                                    )

                                elif duplicate_status != "clear":

                                    st.error(
                                        "Duplicate check failed: "
                                        f"{duplicate_message}"
                                    )

                                else:

                                    success, message = upload_to_google_sheets(
                                        selected_department,
                                        google_sheet_values,
                                        is_edit=False
                                    )

                                    if success:

                                        st.session_state[
                                            upload_report_key
                                        ] = report_df

                                        st.session_state[
                                            "_google_sheet_upload_status"
                                        ] = (
                                            True,
                                            message
                                        )

                                        st.session_state[
                                            upload_submission_key
                                        ] = True

                                        st.rerun()

                                    else:

                                        st.error(
                                            f"Google Sheets upload failed: {message}"
                                        )

                            except Exception as e:

                                st.error(
                                    f"Submission failed: {str(e)}"
                                )

                else:

                    show_final_report(upload_report_key)

            else:

                st.info(
                    f"Upload the {entry_method} marks file after selecting "
                    "the course and CO. The maximum mark will be detected "
                    "automatically from the uploaded file."
                )


    # =====================================================
    # GOOGLE SHEETS UPLOAD STATUS
    # =====================================================

    if "_google_sheet_upload_status" in st.session_state:

        success, message = st.session_state[
            "_google_sheet_upload_status"
        ]

        if success:
            st.success("Confirmed – Google Sheets updated successfully!")
        else:
            st.error(f"Google Sheets upload failed: {message}")


# =========================================================
# TAB 2 - EDIT SCORE
# =========================================================

with tab_edit_assessment:

    st.subheader("Edit score")

    st.caption(
        "Find submitted student assessment records and update "
        "Obtained Mark or Maximum Mark."
    )

    if not selected_course:

        st.info(
            "Please select a Department, Programme Type and Course above."
        )

    elif not selected_programme_type:

        st.warning("Please select a valid Programme Type.")

    else:

        course_context = "_".join([
            normalise(selected_programme_type),
            normalise(selected_course)
        ])

        records_key = f"edit_assessment_records_{course_context}"
        edit_mode_key = f"edit_assessment_mode_{course_context}"

        # -------------------------------------------------
        # LOAD RECORDS
        # -------------------------------------------------

        if st.button(
            "Load Assessment Details",
            key=f"load_assessment_{course_context}"
        ):

            with st.spinner("Loading records from Google Sheets..."):

                success, message, records = fetch_course_assessments(
                    selected_programme_type,
                    course_code,
                    selected_course
                )

            if success:

                parsed_records = []

                assessment_map = {
                    "P1": "PA1",
                    "P2": "PA2",
                    "LE": "LE",
                    "LM": "LM",
                    "ND": "ND"
                }

                component_map = {
                    "T": "Theory",
                    "P": "Practical",
                    "R": "Project",
                    "V": "Viva",
                    "I": "Internship"
                }

                pattern = (
                    r"^(P1|P2|LE|LM|ND)(\d{6})(CO\d+)(T|P|R|V|I)$"
                )

                for record in records:

                    values = record.get("values", [])

                    if len(values) < 8:
                        continue

                    assessment_id = str(values[5]).strip()

                    match = re.fullmatch(pattern, assessment_id)

                    if not match:
                        continue

                    (
                        assessment_code,
                        date_code,
                        co,
                        component_code
                    ) = match.groups()

                    try:

                        assessment_date = datetime.strptime(
                            date_code,
                            "%d%m%y"
                        ).strftime("%d/%m/%Y")

                    except ValueError:

                        continue

                    obtained = pd.to_numeric(
                        values[6], errors="coerce"
                    )

                    maximum = pd.to_numeric(
                        values[7], errors="coerce"
                    )

                    parsed_records.append({

                        "rowNumber": int(record["rowNumber"]),

                        "expected": values[:6],

                        "Admission No": str(values[0]),
                        "Student Name": str(values[1]),
                        "CO": co,
                        "Assessment ID": assessment_id,

                        "Assessment Type": assessment_map[assessment_code],
                        "Assessment Date": assessment_date,
                        "Component Type": component_map[component_code],

                        "Obtained Mark": (
                            float(obtained) if pd.notna(obtained) else 0.0
                        ),

                        "Maximum Mark": (
                            float(maximum) if pd.notna(maximum) else 0.0
                        )
                    })

                st.session_state[records_key] = parsed_records
                st.session_state[edit_mode_key] = False

                st.success(message)

            else:

                st.error(message)

        # -------------------------------------------------
        # DISPLAY LOADED RECORDS
        # -------------------------------------------------

        if records_key in st.session_state:

            all_records = st.session_state[records_key]

            if not all_records:

                st.warning(
                    "No valid assessment records were found for this course."
                )

            else:

                records_df = pd.DataFrame(all_records)

                f1, f2, f3 = st.columns(3)

                with f1:

                    assessment_options = sorted(
                        records_df["Assessment Type"].unique().tolist()
                    )

                    selected_edit_assessment = st.selectbox(
                        "Assessment Type",
                        assessment_options,
                        key=f"edit_assessment_type_{course_context}"
                    )

                with f2:

                    date_options = sorted(
                        records_df.loc[
                            records_df["Assessment Type"]
                            == selected_edit_assessment,
                            "Assessment Date"
                        ].unique().tolist(),
                        key=lambda x: datetime.strptime(x, "%d/%m/%Y")
                    )

                    selected_edit_date = st.selectbox(
                        "Assessment Date",
                        date_options,
                        key=(
                            f"edit_assessment_date_{course_context}_"
                            f"{selected_edit_assessment}"
                        )
                    )

                with f3:

                    component_options = sorted(
                        records_df.loc[
                            (
                                records_df["Assessment Type"]
                                == selected_edit_assessment
                            )
                            &
                            (
                                records_df["Assessment Date"]
                                == selected_edit_date
                            ),
                            "Component Type"
                        ].unique().tolist()
                    )

                    selected_edit_component = st.selectbox(
                        "Component Type",
                        component_options,
                        key=(
                            f"edit_component_{course_context}_"
                            f"{selected_edit_assessment}_"
                            f"{selected_edit_date}"
                        )
                    )

                # -----------------------------------------
                # FILTER MATCHING RECORDS
                # -----------------------------------------

                filtered_records = records_df[
                    (
                        records_df["Assessment Type"]
                        == selected_edit_assessment
                    )
                    &
                    (
                        records_df["Assessment Date"]
                        == selected_edit_date
                    )
                    &
                    (
                        records_df["Component Type"]
                        == selected_edit_component
                    )
                ].copy()

                st.markdown("### Student Assessment Records")

                st.metric(
                    "Number of records",
                    len(filtered_records)
                )

                display_columns = [
                    "Admission No",
                    "Student Name",
                    "CO",
                    "Obtained Mark",
                    "Maximum Mark"
                ]

                original_records = {
                    int(row["rowNumber"]): row
                    for row in all_records
                }

                # -----------------------------------------
                # READ-ONLY TABLE
                # -----------------------------------------

                if not st.session_state.get(edit_mode_key, False):

                    st.dataframe(
                        filtered_records[display_columns],
                        use_container_width=True,
                        hide_index=True
                    )

                    if st.button(
                        "Edit",
                        key=f"enable_edit_{course_context}"
                    ):

                        st.session_state[edit_mode_key] = True
                        st.rerun()

                # -----------------------------------------
                # EDITABLE TABLE
                # -----------------------------------------

                else:

                    st.info(
                        "You can now change the Obtained Mark "
                        "and Maximum Mark columns."
                    )

                    editable_df = filtered_records[
                        display_columns
                    ].copy()

                    editable_df.index = filtered_records[
                        "rowNumber"
                    ].astype(int)

                    edited_df = st.data_editor(
                        editable_df,
                        use_container_width=True,
                        hide_index=True,
                        num_rows="fixed",
                        key=f"assessment_editor_{course_context}",
                        column_config={

                            "Admission No": st.column_config.TextColumn(
                                "Admission No",
                                disabled=True
                            ),

                            "Student Name": st.column_config.TextColumn(
                                "Student Name",
                                disabled=True
                            ),

                            "CO": st.column_config.TextColumn(
                                "CO",
                                disabled=True
                            ),

                            "Obtained Mark": st.column_config.NumberColumn(
                                "Obtained Mark",
                                min_value=0.0,
                                step=0.5,
                                format="%.2f"
                            ),

                            "Maximum Mark": st.column_config.NumberColumn(
                                "Maximum Mark",
                                min_value=0.0,
                                step=0.5,
                                format="%.2f"
                            )
                        }
                    )

                    save_col, cancel_col = st.columns(2)

                    with save_col:

                        if st.button(
                            "Save Changes",
                            key=f"save_assessment_changes_{course_context}"
                        ):

                            updates = []
                            validation_errors = []

                            for row_number, row in edited_df.iterrows():

                                try:

                                    obtained = float(row["Obtained Mark"])
                                    maximum = float(row["Maximum Mark"])

                                except (ValueError, TypeError):

                                    validation_errors.append(
                                        f"Invalid marks in row {row_number}."
                                    )

                                    continue

                                if (
                                    pd.isna(obtained)
                                    or pd.isna(maximum)
                                    or obtained < 0
                                    or maximum <= 0
                                    or obtained > maximum
                                ):

                                    validation_errors.append(
                                        f"Check marks for Admission No "
                                        f"{row['Admission No']}."
                                    )

                                    continue

                                original = original_records.get(
                                    int(row_number)
                                )

                                if original is None:

                                    validation_errors.append(
                                        f"Original record not found for row "
                                        f"{row_number}."
                                    )

                                    continue

                             
...


  
