# attendance_app/face_recognition_logic.py
import face_recognition
import numpy as np
from .models import Student
from datetime import date
from .models import Attendance
from django.utils import timezone

# Global variable to hold known faces data
known_face_encodings = []
known_face_names = []

def load_known_faces():
    """
    Load face encodings and names from the database into memory.
    This should be run once when the server starts.
    """
    global known_face_encodings, known_face_names
    students = Student.objects.all()
    for student in students:
        # Check if encoding exists and is not empty
        if student.encoding:
            try:
                # Encodings are stored as comma-separated strings, convert back to numpy array
                encoding = np.fromstring(student.encoding, dtype=float, sep=',')
                known_face_encodings.append(encoding)
                known_face_names.append(student.name)
            except:
                print(f"Could not parse encoding for {student.name}")
    print("Known faces loaded successfully.")


def update_student_encodings():
    """
    Generates and saves face encodings for all students in the database.
    This is a utility function to be run manually or as a management command.
    """
    students = Student.objects.all()
    for student in students:
        print(f"Processing {student.name}...")
        image = face_recognition.load_image_file(student.photo.path)
        # Assuming one face per photo
        encodings = face_recognition.face_encodings(image)
        if encodings:
            # Convert numpy array to a comma-separated string to store in TextField
            student.encoding = ",".join(map(str, encodings[0]))
            student.save()
        else:
            print(f"Warning: No face found in the photo for {student.name}")


def recognize_faces_in_frame(frame):
    """
    Recognizes faces in a single video frame and marks attendance.
    """
    # Find all face locations and encodings in the current frame
    face_locations = face_recognition.face_locations(frame)
    face_encodings = face_recognition.face_encodings(frame, face_locations)

    face_names = []
    for face_encoding in face_encodings:
        matches = face_recognition.compare_faces(known_face_encodings, face_encoding, tolerance=0.6)
        name = "Unknown"

        face_distances = face_recognition.face_distance(known_face_encodings, face_encoding)
        if len(face_distances) > 0:
            best_match_index = np.argmin(face_distances)
            if matches[best_match_index]:
                name = known_face_names[best_match_index]

        face_names.append(name)

        # Mark attendance if a known student is recognized
        if name != "Unknown":
            mark_attendance(name)

    return face_locations, face_names







def mark_attendance(name):
    student = Student.objects.get(name=name)

    # Check if attendance for this student has been marked today
    # The __date lookup correctly compares only the date part
    if not Attendance.objects.filter(student=student, timestamp__date=timezone.now().date()).exists():

        # Create the attendance record. The timestamp will be set automatically.
        attendance = Attendance(student=student)
        attendance.save()
        print(f"Attendance marked for {name} on {timezone.now().date()}")