# from flask import Flask, jsonify, request
# from database import get_connection, create_database

# app = Flask(__name__)

# create_database()


# # ---------------- CORS ----------------

# @app.after_request
# def add_cors_headers(response):
#     response.headers["Access-Control-Allow-Origin"] = "*"
#     response.headers["Access-Control-Allow-Headers"] = "Content-Type"
#     response.headers["Access-Control-Allow-Methods"] = (
#         "GET, POST, PUT, DELETE, OPTIONS"
#     )
#     return response


# # ---------------- HOME ----------------

# @app.route("/")
# def home():
#     return "Student Attendance and Performance Analysis API is Running!"


# # ---------------- STUDENT APIs ----------------

# # GET all students
# @app.route("/api/students", methods=["GET"])
# def get_students():
#     conn = get_connection()

#     try:
#         cursor = conn.cursor()
#         cursor.execute("""
#             SELECT student_id, roll_no, student_name, year, email
#             FROM students
#             ORDER BY student_id DESC
#         """)

#         rows = cursor.fetchall()

#         students = []

#         for row in rows:
#             students.append({
#                 "studentId": row[0],
#                 "rollNo": row[1],
#                 "name": row[2],
#                 "year": row[3],
#                 "email": row[4]
#             })

#         return jsonify(students)

#     finally:
#         conn.close()


# # ADD student
# @app.route("/api/students", methods=["POST"])
# def add_student():
#     data = request.get_json() or {}

#     roll_no = str(data.get("rollNo", "")).strip()
#     name = data.get("name", "").strip()
#     year = str(data.get("year", "")).strip()
#     email = data.get("email", "").strip()

#     if not roll_no or not name or not year:
#         return jsonify({"error": "Please fill required student details"}), 400

#     conn = get_connection()

#     try:
#         cursor = conn.cursor()

#         cursor.execute("""
#             INSERT INTO students (roll_no, student_name, year, email)
#             VALUES (?, ?, ?, ?)
#         """, (roll_no, name, year, email))

#         conn.commit()

#         return jsonify({
#             "message": "Student added successfully"
#         }), 201

#     except Exception as e:
#         conn.rollback()
#         return jsonify({"error": str(e)}), 400

#     finally:
#         conn.close()


# # UPDATE student
# @app.route("/api/students/<int:student_id>", methods=["PUT"])
# def update_student(student_id):
#     data = request.get_json() or {}

#     roll_no = str(data.get("rollNo", "")).strip()
#     name = data.get("name", "").strip()
#     year = str(data.get("year", "")).strip()
#     email = data.get("email", "").strip()

#     if not roll_no or not name or not year:
#         return jsonify({"error": "Missing student details"}), 400

#     conn = get_connection()

#     try:
#         cursor = conn.cursor()

#         cursor.execute("""
#             UPDATE students
#             SET roll_no = ?, student_name = ?, year = ?, email = ?
#             WHERE student_id = ?
#         """, (roll_no, name, year, email, student_id))

#         if cursor.rowcount == 0:
#             return jsonify({"error": "Student not found"}), 404

#         conn.commit()

#         return jsonify({"message": "Student updated successfully"})

#     except Exception as e:
#         conn.rollback()
#         return jsonify({"error": str(e)}), 400

#     finally:
#         conn.close()


# # DELETE student
# @app.route("/api/students/<int:student_id>", methods=["DELETE"])
# def delete_student(student_id):
#     conn = get_connection()

#     try:
#         cursor = conn.cursor()

#         cursor.execute(
#             "SELECT student_id FROM students WHERE student_id = ?",
#             (student_id,)
#         )

#         if cursor.fetchone() is None:
#             return jsonify({"error": "Student not found"}), 404

#         cursor.execute(
#             "DELETE FROM attendance WHERE student_id = ?",
#             (student_id,)
#         )

#         cursor.execute(
#             "DELETE FROM performance WHERE student_id = ?",
#             (student_id,)
#         )

#         cursor.execute(
#             "DELETE FROM students WHERE student_id = ?",
#             (student_id,)
#         )

#         conn.commit()

#         return jsonify({"message": "Student deleted successfully"})

#     except Exception as e:
#         conn.rollback()
#         return jsonify({"error": str(e)}), 500

#     finally:
#         conn.close()


# # ---------------- ATTENDANCE APIs ----------------

# # GET attendance with filters
# @app.route("/api/attendance", methods=["GET"])
# def get_attendance():
#     year = request.args.get("year")
#     subject = request.args.get("subject")
#     month = request.args.get("month")

#     conn = get_connection()

#     try:
#         cursor = conn.cursor()

#         query = """
#             SELECT
#                 s.roll_no,
#                 s.student_name,
#                 s.year,
#                 a.subject,
#                 a.date,
#                 a.status
#             FROM attendance a
#             JOIN students s ON a.student_id = s.student_id
#             WHERE 1=1
#         """

#         params = []

#         if year and year != "All":
#             query += " AND s.year = ?"
#             params.append(year)

#         if subject and subject != "All Subjects":
#             query += " AND a.subject = ?"
#             params.append(subject)

#         if month and month != "All":
#             query += " AND strftime('%m', a.date) = ?"
#             params.append(str(month).zfill(2))

#         query += " ORDER BY a.date DESC"

#         cursor.execute(query, params)
#         rows = cursor.fetchall()

#         records = []

#         for row in rows:
#             records.append({
#                 "rollNo": row[0],
#                 "name": row[1],
#                 "year": row[2],
#                 "subject": row[3],
#                 "date": row[4],
#                 "status": row[5]
#             })

#         return jsonify(records)

#     finally:
#         conn.close()


# # SAVE attendance (multiple records)
# @app.route("/api/attendance", methods=["POST"])
# def save_attendance():
#     data = request.get_json() or {}
#     records = data.get("records", [])

#     if not records:
#         return jsonify({"error": "No attendance records provided"}), 400

#     conn = get_connection()

#     try:
#         cursor = conn.cursor()

#         for record in records:
#             roll_no = str(record.get("rollNo", "")).strip()
#             subject = record.get("subject")
#             date = record.get("date")
#             status = record.get("status")

#             if not roll_no or not subject or not date:
#                 raise ValueError("Missing attendance details")

#             if status not in ["Present", "Absent"]:
#                 raise ValueError("Invalid attendance status")

#             cursor.execute(
#                 "SELECT student_id FROM students WHERE roll_no = ?",
#                 (roll_no,)
#             )

#             student = cursor.fetchone()

#             if student is None:
#                 raise ValueError("Student not found: " + roll_no)

#             student_id = student[0]

#             cursor.execute("""
#                 SELECT attendance_id
#                 FROM attendance
#                 WHERE student_id = ? AND subject = ? AND date = ?
#             """, (student_id, subject, date))

#             existing = cursor.fetchone()

#             if existing:
#                 cursor.execute("""
#                     UPDATE attendance
#                     SET status = ?
#                     WHERE attendance_id = ?
#                 """, (status, existing[0]))

#             else:
#                 cursor.execute("""
#                     INSERT INTO attendance
#                     (student_id, subject, date, status)
#                     VALUES (?, ?, ?, ?)
#                 """, (student_id, subject, date, status))

#         conn.commit()

#         return jsonify({
#             "message": "Attendance saved successfully"
#         }), 201

#     except Exception as e:
#         conn.rollback()
#         return jsonify({"error": str(e)}), 400

#     finally:
#         conn.close()


# # UPDATE attendance status from report page
# @app.route("/api/attendance/update", methods=["PUT"])
# def update_attendance():
#     data = request.get_json() or {}

#     roll_no = str(data.get("rollNo", "")).strip()
#     subject = data.get("subject")
#     date = data.get("date")
#     status = data.get("status")

#     if not roll_no or not subject or not date:
#         return jsonify({"error": "Missing attendance details"}), 400

#     if status not in ["Present", "Absent"]:
#         return jsonify({"error": "Invalid attendance status"}), 400

#     conn = get_connection()

#     try:
#         cursor = conn.cursor()

#         cursor.execute(
#             "SELECT student_id FROM students WHERE roll_no = ?",
#             (roll_no,)
#         )

#         student = cursor.fetchone()

#         if student is None:
#             return jsonify({"error": "Student not found"}), 404

#         student_id = student[0]

#         cursor.execute("""
#             UPDATE attendance
#             SET status = ?
#             WHERE student_id = ?
#             AND subject = ?
#             AND date = ?
#         """, (status, student_id, subject, date))

#         if cursor.rowcount == 0:
#             cursor.execute("""
#                 INSERT INTO attendance
#                 (student_id, subject, date, status)
#                 VALUES (?, ?, ?, ?)
#             """, (student_id, subject, date, status))

#         conn.commit()

#         return jsonify({
#             "message": "Attendance updated successfully",
#             "rollNo": roll_no,
#             "subject": subject,
#             "date": date,
#             "status": status
#         })

#     except Exception as e:
#         conn.rollback()
#         return jsonify({"error": str(e)}), 500

#     finally:
#         conn.close()


# # ---------------- PERFORMANCE APIs ----------------

# PERFORMANCE_SUBJECTS = [
#     "data_science",
#     "cn",
#     "oops",
#     "dsa",
#     "oops_lab",
#     "cn_lab"
# ]


# # SAVE performance
# @app.route("/api/performance", methods=["POST"])
# def save_performance():
#     data = request.get_json() or {}

#     roll_no = str(data.get("rollNo", "")).strip()
#     marks = data.get("marks", [])

#     if not roll_no or not isinstance(marks, list) or len(marks) != 6:
#         return jsonify({"error": "Provide rollNo and six subject marks"}), 400

#     try:
#         marks = [float(mark) for mark in marks]

#         if any(mark < 0 or mark > 100 for mark in marks):
#             return jsonify({"error": "Marks must be between 0 and 100"}), 400

#     except (TypeError, ValueError):
#         return jsonify({"error": "Invalid marks"}), 400

#     conn = get_connection()

#     try:
#         cursor = conn.cursor()

#         cursor.execute(
#             "SELECT student_id FROM students WHERE roll_no = ?",
#             (roll_no,)
#         )

#         student = cursor.fetchone()

#         if student is None:
#             return jsonify({"error": "Student not found"}), 404

#         student_id = student[0]

#         columns = ", ".join(PERFORMANCE_SUBJECTS)
#         placeholders = ", ".join(["?"] * 7)

#         update_values = ", ".join(
#             [f"{column} = ?" for column in PERFORMANCE_SUBJECTS]
#         )

#         cursor.execute(f"""
#             INSERT INTO performance (student_id, {columns})
#             VALUES ({placeholders})
#             ON CONFLICT(student_id) DO UPDATE SET
#             {update_values},
#             updated_at = CURRENT_TIMESTAMP
#         """, [student_id] + marks + marks)

#         conn.commit()

#         return jsonify({"message": "Performance saved successfully"})

#     except Exception as e:
#         conn.rollback()
#         return jsonify({"error": str(e)}), 500

#     finally:
#         conn.close()


# # GET performance by roll number
# @app.route("/api/performance", methods=["GET"])
# def get_performance():
#     roll_no = request.args.get("rollNo")

#     if not roll_no:
#         return jsonify({"error": "Roll number is required"}), 400

#     conn = get_connection()

#     try:
#         cursor = conn.cursor()

#         cursor.execute("""
#             SELECT
#                 s.roll_no,
#                 s.student_name,
#                 s.year,
#                 p.data_science,
#                 p.cn,
#                 p.oops,
#                 p.dsa,
#                 p.oops_lab,
#                 p.cn_lab,
#                 p.updated_at
#             FROM performance p
#             JOIN students s ON p.student_id = s.student_id
#             WHERE s.roll_no = ?
#         """, (roll_no,))

#         row = cursor.fetchone()

#         if row is None:
#             return jsonify({"error": "Performance record not found"}), 404

#         marks = list(row[3:9])
#         total = sum(marks)
#         percentage = round(total / 6, 2)

#         if percentage >= 90:
#             grade = "A+"
#         elif percentage >= 80:
#             grade = "A"
#         elif percentage >= 70:
#             grade = "B"
#         elif percentage >= 60:
#             grade = "C"
#         elif percentage >= 50:
#             grade = "D"
#         else:
#             grade = "F"

#         highest_index = marks.index(max(marks))

#         result = {
#             "rollNo": row[0],
#             "name": row[1],
#             "year": row[2],
#             "marks": marks,
#             "total": total,
#             "percentage": percentage,
#             "grade": grade,
#             "highestSubject": PERFORMANCE_SUBJECTS[highest_index],
#             "updatedAt": row[9]
#         }

#         return jsonify(result)

#     finally:
#         conn.close()


# # ---------------- START FLASK ----------------

# if __name__ == "__main__":
#     app.run(debug=True)


from flask import Flask, jsonify, request
from database import get_connection, create_database

app = Flask(__name__)

create_database()


# ---------------- CORS ----------------

@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = (
        "GET, POST, PUT, DELETE, OPTIONS"
    )
    return response


# ---------------- HOME ----------------

@app.route("/")
def home():
    return "Student Attendance and Performance Analysis API is Running!"


# ---------------- STUDENT APIs ----------------

# GET all students
@app.route("/api/students", methods=["GET"])
def get_students():
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT student_id, roll_no, student_name, year, email
            FROM students
            ORDER BY student_id DESC
        """)

        rows = cursor.fetchall()

        students = []

        for row in rows:
            students.append({
                "studentId": row[0],
                "rollNo": row[1],
                "name": row[2],
                "year": row[3],
                "email": row[4]
            })

        return jsonify(students)

    finally:
        conn.close()


# ADD student
@app.route("/api/students", methods=["POST"])
def add_student():
    data = request.get_json() or {}

    roll_no = str(data.get("rollNo", "")).strip()
    name = data.get("name", "").strip()
    year = str(data.get("year", "")).strip()
    email = data.get("email", "").strip()

    if not roll_no or not name or not year:
        return jsonify({"error": "Please fill required student details"}), 400

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO students (roll_no, student_name, year, email)
            VALUES (?, ?, ?, ?)
        """, (roll_no, name, year, email))

        conn.commit()

        return jsonify({
            "message": "Student added successfully"
        }), 201

    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400

    finally:
        conn.close()


# UPDATE student
@app.route("/api/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    data = request.get_json() or {}

    roll_no = str(data.get("rollNo", "")).strip()
    name = data.get("name", "").strip()
    year = str(data.get("year", "")).strip()
    email = data.get("email", "").strip()

    if not roll_no or not name or not year:
        return jsonify({"error": "Missing student details"}), 400

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE students
            SET roll_no = ?, student_name = ?, year = ?, email = ?
            WHERE student_id = ?
        """, (roll_no, name, year, email, student_id))

        if cursor.rowcount == 0:
            return jsonify({"error": "Student not found"}), 404

        conn.commit()

        return jsonify({"message": "Student updated successfully"})

    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400

    finally:
        conn.close()


# DELETE student
@app.route("/api/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            "SELECT student_id FROM students WHERE student_id = ?",
            (student_id,)
        )

        if cursor.fetchone() is None:
            return jsonify({"error": "Student not found"}), 404

        cursor.execute(
            "DELETE FROM attendance WHERE student_id = ?",
            (student_id,)
        )

        cursor.execute(
            "DELETE FROM performance WHERE student_id = ?",
            (student_id,)
        )

        cursor.execute(
            "DELETE FROM students WHERE student_id = ?",
            (student_id,)
        )

        conn.commit()

        return jsonify({"message": "Student deleted successfully"})

    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 500

    finally:
        conn.close()


# ---------------- ATTENDANCE APIs ----------------

# GET attendance with filters
@app.route("/api/attendance", methods=["GET"])
def get_attendance():
    year = request.args.get("year")
    subject = request.args.get("subject")
    month = request.args.get("month")

    conn = get_connection()

    try:
        cursor = conn.cursor()

        query = """
            SELECT
                s.roll_no,
                s.student_name,
                s.year,
                a.subject,
                a.date,
                a.status
            FROM attendance a
            JOIN students s ON a.student_id = s.student_id
            WHERE 1=1
        """

        params = []

        if year and year != "All":
            query += " AND s.year = ?"
            params.append(year)

        if subject and subject != "All Subjects":
            query += " AND a.subject = ?"
            params.append(subject)

        if month and month != "All":
            query += " AND strftime('%m', a.date) = ?"
            params.append(str(month).zfill(2))

        query += " ORDER BY a.date DESC"

        cursor.execute(query, params)
        rows = cursor.fetchall()

        records = []

        for row in rows:
            records.append({
                "rollNo": row[0],
                "name": row[1],
                "year": row[2],
                "subject": row[3],
                "date": row[4],
                "status": row[5]
            })

        return jsonify(records)

    finally:
        conn.close()


# SAVE attendance (multiple records)
@app.route("/api/attendance", methods=["POST"])
def save_attendance():
    data = request.get_json() or {}
    records = data.get("records", [])

    if not records:
        return jsonify({"error": "No attendance records provided"}), 400

    conn = get_connection()

    try:
        cursor = conn.cursor()

        for record in records:
            roll_no = str(record.get("rollNo", "")).strip()
            subject = record.get("subject")
            date = record.get("date")
            status = record.get("status")

            if not roll_no or not subject or not date:
                raise ValueError("Missing attendance details")

            if status not in ["Present", "Absent"]:
                raise ValueError("Invalid attendance status")

            cursor.execute(
                "SELECT student_id FROM students WHERE roll_no = ?",
                (roll_no,)
            )

            student = cursor.fetchone()

            if student is None:
                raise ValueError("Student not found: " + roll_no)

            student_id = student[0]

            cursor.execute("""
                SELECT attendance_id
                FROM attendance
                WHERE student_id = ? AND subject = ? AND date = ?
            """, (student_id, subject, date))

            existing = cursor.fetchone()

            if existing:
                cursor.execute("""
                    UPDATE attendance
                    SET status = ?
                    WHERE attendance_id = ?
                """, (status, existing[0]))

            else:
                cursor.execute("""
                    INSERT INTO attendance
                    (student_id, subject, date, status)
                    VALUES (?, ?, ?, ?)
                """, (student_id, subject, date, status))

        conn.commit()

        return jsonify({
            "message": "Attendance saved successfully"
        }), 201

    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400

    finally:
        conn.close()


# UPDATE attendance status from report page
@app.route("/api/attendance/update", methods=["PUT"])
def update_attendance():
    data = request.get_json() or {}

    roll_no = str(data.get("rollNo", "")).strip()
    subject = data.get("subject")
    date = data.get("date")
    status = data.get("status")

    if not roll_no or not subject or not date:
        return jsonify({"error": "Missing attendance details"}), 400

    if status not in ["Present", "Absent"]:
        return jsonify({"error": "Invalid attendance status"}), 400

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            "SELECT student_id FROM students WHERE roll_no = ?",
            (roll_no,)
        )

        student = cursor.fetchone()

        if student is None:
            return jsonify({"error": "Student not found"}), 404

        student_id = student[0]

        cursor.execute("""
            UPDATE attendance
            SET status = ?
            WHERE student_id = ?
            AND subject = ?
            AND date = ?
        """, (status, student_id, subject, date))

        if cursor.rowcount == 0:
            cursor.execute("""
                INSERT INTO attendance
                (student_id, subject, date, status)
                VALUES (?, ?, ?, ?)
            """, (student_id, subject, date, status))

        conn.commit()

        return jsonify({
            "message": "Attendance updated successfully",
            "rollNo": roll_no,
            "subject": subject,
            "date": date,
            "status": status
        })

    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 500

    finally:
        conn.close()


# ---------------- PERFORMANCE APIs ----------------

PERFORMANCE_SUBJECTS = [
    "data_science",
    "cn",
    "oops",
    "dsa",
    "oops_lab",
    "cn_lab"
]


# SAVE performance
@app.route("/api/performance", methods=["POST"])
def save_performance():
    data = request.get_json() or {}

    roll_no = str(data.get("rollNo", "")).strip()
    marks = data.get("marks", [])

    if not roll_no or not isinstance(marks, list) or len(marks) != 6:
        return jsonify({"error": "Provide rollNo and six subject marks"}), 400

    try:
        marks = [float(mark) for mark in marks]

        if any(mark < 0 or mark > 100 for mark in marks):
            return jsonify({"error": "Marks must be between 0 and 100"}), 400

    except (TypeError, ValueError):
        return jsonify({"error": "Invalid marks"}), 400

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            "SELECT student_id FROM students WHERE roll_no = ?",
            (roll_no,)
        )

        student = cursor.fetchone()

        if student is None:
            return jsonify({"error": "Student not found"}), 404

        student_id = student[0]

        columns = ", ".join(PERFORMANCE_SUBJECTS)

        placeholders = ", ".join(["?"] * 7)

        update_values = ", ".join(
            [f"{column} = ?" for column in PERFORMANCE_SUBJECTS]
        )

        # INSERT / UPDATE performance with updated_at
        cursor.execute(f"""
            INSERT INTO performance
            (student_id, {columns}, updated_at)
            VALUES ({placeholders}, CURRENT_TIMESTAMP)

            ON CONFLICT(student_id) DO UPDATE SET
            {update_values},
            updated_at = CURRENT_TIMESTAMP
        """, [student_id] + marks + marks)

        conn.commit()

        return jsonify({
            "message": "Performance saved successfully"
        })

    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 500

    finally:
        conn.close()


# GET performance by roll number
@app.route("/api/performance", methods=["GET"])
def get_performance():
    roll_no = request.args.get("rollNo")

    if not roll_no:
        return jsonify({"error": "Roll number is required"}), 400

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                s.roll_no,
                s.student_name,
                s.year,
                p.data_science,
                p.cn,
                p.oops,
                p.dsa,
                p.oops_lab,
                p.cn_lab,
                p.updated_at
            FROM performance p
            JOIN students s ON p.student_id = s.student_id
            WHERE s.roll_no = ?
        """, (roll_no,))

        row = cursor.fetchone()

        if row is None:
            return jsonify({
                "error": "Performance record not found"
            }), 404

        marks = list(row[3:9])

        total = sum(marks)

        percentage = round(total / 6, 2)

        if percentage >= 90:
            grade = "A+"
        elif percentage >= 80:
            grade = "A"
        elif percentage >= 70:
            grade = "B"
        elif percentage >= 60:
            grade = "C"
        elif percentage >= 50:
            grade = "D"
        else:
            grade = "F"

        highest_index = marks.index(max(marks))

        result = {
            "rollNo": row[0],
            "name": row[1],
            "year": row[2],
            "marks": marks,
            "total": total,
            "percentage": percentage,
            "grade": grade,
            "highestSubject": PERFORMANCE_SUBJECTS[highest_index],
            "updatedAt": row[9]
        }

        return jsonify(result)

    finally:
        conn.close()


# ---------------- START FLASK ----------------

if __name__ == "__main__":
    app.run(debug=True)

