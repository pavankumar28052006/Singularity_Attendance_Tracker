# core_logic.py
import cv2
import face_recognition
import numpy as np
from pymongo import MongoClient
from datetime import datetime, timedelta
from dotenv import load_dotenv
import os
import time

# Load environment variables from .env file
load_dotenv()

# Global variables for cooldown tracking
last_recognition_time = {}
last_unknown_time = 0
RECOGNITION_COOLDOWN = 10  # seconds between recognitions for same person
UNKNOWN_COOLDOWN = 5      # seconds between unknown person detections
AUTO_CHECKOUT_MINUTES = 30  # Auto check-out after 30 minutes of not being seen

# Load environment variables from .env file
load_dotenv()

# Connect to MongoDB
try:
    client = MongoClient(os.getenv("MONGO_URI"))
    db = client.smart_lab
    members_collection = db.members
    attendance_collection = db.attendance
    unknowns_collection = db.unknowns
    print("MongoDB connected successfully!")
except Exception as e:
    print(f"Error connecting to MongoDB: {e}")
    client = None
    db = None

def load_known_faces():
    """Loads member photos from the local faces/ directory and encodes them."""
    if db is None:
        print("MongoDB is not connected. Cannot load faces.")
        return [], []

    known_face_encodings = []
    known_face_ids = []
    
    print("Loading known faces from faces/ directory...")
    if not os.path.exists("faces"):
        print("Faces directory does not exist!")
        return [], []
    
    face_files = [f for f in os.listdir("faces") if f.endswith(".npy")]
    print(f"Found {len(face_files)} face encoding files: {face_files}")
    
    # In this local version, we'll store encoded face data locally for speed
    # A more robust solution would store these in a DB or a dedicated file storage service
    for filename in face_files:
        student_id = os.path.splitext(filename)[0]
        try:
            encoding = np.load(f"faces/{filename}")
            
            # Validate encoding quality
            if encoding.shape[0] != 128:
                print(f"Warning: Invalid encoding shape for {student_id}: {encoding.shape}")
                continue
                
            known_face_encodings.append(encoding)
            known_face_ids.append(student_id)
            print(f"Loaded encoding for student: {student_id} (shape: {encoding.shape})")
        except Exception as e:
            print(f"Error loading face encoding for {student_id}: {e}")
    
    print(f"Successfully loaded {len(known_face_encodings)} face encodings")
    return known_face_encodings, known_face_ids

def process_frame_and_log(frame, known_encodings, known_ids):
    """Detects faces in a frame and logs attendance."""
    global last_recognition_time, last_unknown_time
    
    if db is None:
        print("Database not connected!")
        return []
    
    # Run auto checkout check periodically
    auto_checkout_inactive_users()
    
    # Make sure we're working with the right frame format
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    face_locations = face_recognition.face_locations(rgb_frame)
    face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

    print(f"Found {len(face_locations)} faces in frame")
    print(f"Known faces loaded: {len(known_encodings)}")
    print(f"Known IDs: {known_ids}")

    recognized_ids = []
    current_time = time.time()
    
    for i, face_encoding in enumerate(face_encodings):
        # Use a more lenient tolerance for better recognition
        matches = face_recognition.compare_faces(known_encodings, face_encoding, tolerance=0.6)
        face_distances = face_recognition.face_distance(known_encodings, face_encoding)
        
        print(f"Face {i}: matches = {matches}")
        print(f"Face {i}: distances = {face_distances}")
        
        if True in matches:
            # Get the best match (smallest distance)
            best_match_index = np.argmin(face_distances)
            if matches[best_match_index]:
                student_id = known_ids[best_match_index]
                confidence = 1 - face_distances[best_match_index]
                print(f"Best match: {student_id} with confidence: {confidence:.2f}")
                
                # Check cooldown for this student
                if student_id not in last_recognition_time or (current_time - last_recognition_time[student_id]) >= RECOGNITION_COOLDOWN:
                    print(f"Recognized student: {student_id} (logging attendance)")
                    log_attendance(student_id)
                    last_recognition_time[student_id] = current_time
                    recognized_ids.append(student_id)
                else:
                    print(f"Recognized student: {student_id} (cooldown active, not logging)")
        else:
            print(f"No matches found for face {i}")
            # Check cooldown for unknown person
            if (current_time - last_unknown_time) >= UNKNOWN_COOLDOWN:
                print("Unknown face detected (logging)")
                log_unknown_person(frame)
                last_unknown_time = current_time
            else:
                print("Unknown face detected (cooldown active, not logging)")
    return recognized_ids

def auto_checkout_inactive_users():
    """Automatically checks out users who haven't been seen for a specified time."""
    if db is None:
        print("Database not connected!")
        return
    
    try:
        # Find all active sessions
        active_sessions = list(attendance_collection.find({"checkOut": None}))
        current_time = datetime.now()
        checkout_threshold = timedelta(minutes=AUTO_CHECKOUT_MINUTES)
        
        for session in active_sessions:
            last_seen = session.get('lastSeen', session.get('checkIn'))
            if last_seen and (current_time - last_seen) > checkout_threshold:
                # Auto check-out this user
                attendance_collection.update_one(
                    {"_id": session["_id"]},
                    {"$set": {"checkOut": current_time, "autoCheckOut": True}}
                )
                print(f"Auto checked-out {session.get('studentId')} after {AUTO_CHECKOUT_MINUTES} minutes of inactivity")
                
    except Exception as e:
        print(f"Error during auto checkout: {e}")

def log_attendance(student_id):
    """Logs check-in or check-out in MongoDB."""
    current_time = datetime.now()
    member_data = members_collection.find_one({"studentId": student_id})
    if not member_data:
        print(f"Member not found: {student_id}")
        return

    # Check for an active session
    active_session = attendance_collection.find_one({
        "studentId": student_id,
        "checkOut": None
    })

    if not active_session:
        # User is not checked in, create a new session
        attendance_collection.insert_one({
            "studentId": student_id,
            "name": member_data.get("name"),
            "checkIn": current_time,
            "checkOut": None,
            "lastSeen": current_time
        })
        print(f"Check-in logged for {student_id}")
    else:
        # User is already checked in, update their lastSeen time
        attendance_collection.update_one(
            {"_id": active_session["_id"]},
            {"$set": {"lastSeen": current_time}}
        )
        print(f"Last seen time updated for {student_id}")

def log_unknown_person(frame):
    """Saves an unknown person's image to a local directory and logs it."""
    if db is None:
        return
        
    current_time = datetime.now()
    filename = f"unknowns/unknown_{current_time.strftime('%Y%m%d%H%M%S')}.jpg"
    if not os.path.exists("unknowns"):
        os.makedirs("unknowns")
    
    cv2.imwrite(filename, frame)
    
    unknowns_collection.insert_one({
        "timestamp": current_time,
        "imageUrl": filename
    })
    print(f"Unknown person detected and logged.")
    
def checkout_all_users():
    """Checks out all currently active users."""
    if db is None:
        print("Database not connected!")
        return 0
    
    try:
        current_time = datetime.now()
        
        # Update all active sessions to check out
        result = attendance_collection.update_many(
            {"checkOut": None},
            {"$set": {"checkOut": current_time, "bulkCheckOut": True}}
        )
        
        print(f"Bulk check-out completed for {result.modified_count} users")
        return result.modified_count
        
    except Exception as e:
        print(f"Error during bulk checkout: {e}")
        return 0

def manual_checkout(student_id):
    """Manually checks out a user."""
    if db is None:
        print("Database not connected!")
        return False
    
    try:
        # Find active session for this student
        active_session = attendance_collection.find_one({
            "studentId": student_id,
            "checkOut": None
        })
        
        if active_session:
            # Check out the user
            attendance_collection.update_one(
                {"_id": active_session["_id"]},
                {"$set": {"checkOut": datetime.now(), "manualCheckOut": True}}
            )
            print(f"Manual check-out completed for {student_id}")
            return True
        else:
            print(f"No active session found for {student_id}")
            return False
            
    except Exception as e:
        print(f"Error during manual checkout: {e}")
        return False

def migrate_existing_records():
    """Migrates existing attendance records to include lastSeen field."""
    if db is None:
        print("Database not connected!")
        return
    
    try:
        # Find all records that don't have a lastSeen field
        records_to_update = attendance_collection.find({"lastSeen": {"$exists": False}})
        count = 0
        
        for record in records_to_update:
            # Set lastSeen to checkIn time for existing records
            attendance_collection.update_one(
                {"_id": record["_id"]},
                {"$set": {"lastSeen": record["checkIn"]}}
            )
            count += 1
        
        if count > 0:
            print(f"Migrated {count} existing attendance records to include lastSeen field")
        else:
            print("No records needed migration")
            
    except Exception as e:
        print(f"Error during migration: {e}")

def register_member_local(name, student_id, photo_path):
    """Registers a new member and encodes their face for local storage."""
    if db is None:
        return False
    
    try:
        # Check if student ID already exists
        existing_member = members_collection.find_one({"studentId": student_id})
        if existing_member:
            print(f"Student ID {student_id} already exists!")
            return False
        
        # Check if face encoding file already exists
        if os.path.exists(f"faces/{student_id}.npy"):
            print(f"Face encoding for {student_id} already exists!")
            return False
        
        image = face_recognition.load_image_file(photo_path)
        face_encodings = face_recognition.face_encodings(image)
        
        if len(face_encodings) == 0:
            print(f"No face found in the image for {student_id}")
            return False
        
        encoding = face_encodings[0]
        
        # Create faces directory if it doesn't exist
        if not os.path.exists("faces"):
            os.makedirs("faces")
        
        # Save the encoding to a local file
        np.save(f"faces/{student_id}.npy", encoding)
        
        # Insert member data into MongoDB
        members_collection.insert_one({
            "name": name,
            "studentId": student_id,
            "registrationDate": datetime.now()
        })
        
        print(f"Successfully registered member: {name} ({student_id})")
        return True
        
    except Exception as e:
        print(f"Error during registration: {e}")
        return False