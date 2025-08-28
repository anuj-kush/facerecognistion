

# attendance_app/views.py
from django.shortcuts import render
from django.http import StreamingHttpResponse
import cv2
import threading
from .face_recognition_logic import load_known_faces, recognize_faces_in_frame

# A lock to prevent race conditions when accessing the camera
camera_lock = threading.Lock()
# Global variable to hold the camera object
video_capture = None

# Load known faces once when the server starts
load_known_faces()

def index(request):
    """Renders the main page."""
    return render(request, 'attendence_app/index.html')

def stream_video():
    """Generator function that yields video frames."""
    global video_capture
    
    with camera_lock:
        if video_capture is None or not video_capture.isOpened():
            video_capture = cv2.VideoCapture(0)
        
        if not video_capture.isOpened():
            print("Error: Could not open video stream.")
            return

    while True:
        with camera_lock:
            success, frame = video_capture.read()
        
        if not success:
            break
        
        # Resize frame for faster processing
        small_frame = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        # Recognize faces
        face_locations, face_names = recognize_faces_in_frame(rgb_small_frame)

        # Display the results on the original frame size
        for (top, right, bottom, left), name in zip(face_locations, face_names):
            top *= 2
            right *= 2
            bottom *= 2
            left *= 2
            
            # Draw a box around the face
            cv2.rectangle(frame, (left, top), (right, bottom), (0, 0, 255), 2)
            
            # Draw a label with a name below the face
            cv2.rectangle(frame, (left, bottom - 35), (right, bottom), (0, 0, 255), cv2.FILLED)
            font = cv2.FONT_HERSHEY_DUPLEX
            cv2.putText(frame, name, (left + 6, bottom - 6), font, 1.0, (255, 255, 255), 1)

        # Encode the frame in JPEG format
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()

        # Yield the frame in byte format
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        
    with camera_lock:
        if video_capture is not None:
            video_capture.release()
            video_capture = None

def video_feed(request):
    """Returns the streaming video response."""
    return StreamingHttpResponse(stream_video(),
                                 content_type='multipart/x-mixed-replace; boundary=frame')