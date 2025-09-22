# app.py
import streamlit as st
import cv2
import core_logic
import face_recognition
import time
import os
from datetime import datetime, timedelta
import numpy as np
from PIL import Image

# Configure Streamlit page
st.set_page_config(
    page_title="MSC Lab Tracker",
    page_icon="🔬",
    layout="centered"
)

# Custom CSS styling to match MSC community theme
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap');
    
    /* Global Styling */
    .main {
        padding-top: 2rem;
    }
    
    /* Custom CSS Variables for MSC Theme */
    :root {
        --primary-color: #2E86AB;
        --secondary-color: #A23B72;
        --accent-color: #F18F01;
        --success-color: #06D6A0;
        --warning-color: #FFD23F;
        --error-color: #EE5A52;
        --text-dark: #2C3E50;
        --text-light: #7F8C8D;
        --background-light: #F8F9FA;
        --card-shadow: 0 4px 6px rgba(0, 0, 0, 0.07);
    }
    
    /* Main Title Styling */
    h1 {
        font-family: 'Poppins', sans-serif !important;
        font-weight: 700 !important;
        color: var(--primary-color) !important;
        text-align: center !important;
        margin-bottom: 2rem !important;
        font-size: 2.5rem !important;
        background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    /* Section Headers */
    h2, h3 {
        font-family: 'Poppins', sans-serif !important;
        color: var(--text-dark) !important;
        font-weight: 600 !important;
        margin-bottom: 1.5rem !important;
    }
    
    /* Sidebar Styling */
    .css-1d391kg {
        background: linear-gradient(180deg, var(--primary-color) 0%, var(--secondary-color) 100%) !important;
    }
    
    .css-1d391kg .css-1v0mbdj {
        color: white !important;
        font-family: 'Poppins', sans-serif !important;
        font-weight: 600 !important;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(45deg, var(--primary-color), var(--secondary-color)) !important;
        color: white !important;
        border: none !important;
        border-radius: 25px !important;
        padding: 0.5rem 2rem !important;
        font-family: 'Poppins', sans-serif !important;
        font-weight: 500 !important;
        transition: all 0.3s ease !important;
        box-shadow: var(--card-shadow) !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 15px rgba(46, 134, 171, 0.3) !important;
    }
    
    /* Form Inputs */
    .stTextInput > div > div > input {
        border: 2px solid #E0E6ED !important;
        border-radius: 10px !important;
        padding: 0.75rem !important;
        font-family: 'Poppins', sans-serif !important;
        transition: border-color 0.3s ease !important;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: var(--primary-color) !important;
        box-shadow: 0 0 0 3px rgba(46, 134, 171, 0.1) !important;
    }
    
    /* Radio Buttons */
    .stRadio > div {
        background: white !important;
        padding: 1rem !important;
        border-radius: 10px !important;
        box-shadow: var(--card-shadow) !important;
        border: 1px solid #E0E6ED !important;
    }
    
    /* File Uploader */
    .stFileUploader > div > div {
        border: 2px dashed var(--primary-color) !important;
        border-radius: 10px !important;
        background: rgba(46, 134, 171, 0.05) !important;
        padding: 2rem !important;
    }
    
    /* Success Messages */
    .stSuccess {
        background: linear-gradient(90deg, rgba(6, 214, 160, 0.1) 0%, rgba(6, 214, 160, 0.05) 100%) !important;
        border-left: 4px solid var(--success-color) !important;
        border-radius: 0 10px 10px 0 !important;
        padding: 1rem !important;
        font-family: 'Poppins', sans-serif !important;
    }
    
    /* Error Messages */
    .stError {
        background: linear-gradient(90deg, rgba(238, 90, 82, 0.1) 0%, rgba(238, 90, 82, 0.05) 100%) !important;
        border-left: 4px solid var(--error-color) !important;
        border-radius: 0 10px 10px 0 !important;
        padding: 1rem !important;
        font-family: 'Poppins', sans-serif !important;
    }
    
    /* Info Messages */
    .stInfo {
        background: linear-gradient(90deg, rgba(46, 134, 171, 0.1) 0%, rgba(46, 134, 171, 0.05) 100%) !important;
        border-left: 4px solid var(--primary-color) !important;
        border-radius: 0 10px 10px 0 !important;
        padding: 1rem !important;
        font-family: 'Poppins', sans-serif !important;
    }
    
    /* Metrics Cards */
    .css-1r6slb0 {
        background: white !important;
        border: 1px solid #E0E6ED !important;
        border-radius: 15px !important;
        box-shadow: var(--card-shadow) !important;
        padding: 1.5rem !important;
    }
    
    /* Tables */
    .stDataFrame {
        border-radius: 10px !important;
        overflow: hidden !important;
        box-shadow: var(--card-shadow) !important;
    }
    
    /* Dividers */
    hr {
        border: none !important;
        height: 2px !important;
        background: linear-gradient(90deg, var(--primary-color), var(--secondary-color)) !important;
        margin: 2rem 0 !important;
        border-radius: 1px !important;
    }
    
    /* Camera Input Styling */
    .stCamera > div {
        border: 2px solid var(--primary-color) !important;
        border-radius: 15px !important;
        background: rgba(46, 134, 171, 0.05) !important;
        padding: 1rem !important;
    }
    
    /* Form Container */
    .stForm {
        background: white !important;
        border-radius: 15px !important;
        box-shadow: var(--card-shadow) !important;
        border: 1px solid #E0E6ED !important;
        padding: 2rem !important;
        margin: 1rem 0 !important;
    }
    
    /* Hide Streamlit Branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #f1f1f1;
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(45deg, var(--primary-color), var(--secondary-color));
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: var(--secondary-color);
    }
</style>
""", unsafe_allow_html=True)

# Streamlit UI
st.title("Singularity Lab Attendance & Security Tracker")

# Check if MongoDB is connected
if core_logic.db is None:
    st.error("Application could not connect to MongoDB. Please check your .env file and connection string.")
    st.stop()

# Migrate existing records to include lastSeen field (run once)
core_logic.migrate_existing_records()

# Initialize state with persistence
if 'known_faces' not in st.session_state:
    st.session_state.known_faces, st.session_state.known_ids = core_logic.load_known_faces()
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'user_authenticated' not in st.session_state:
    st.session_state.user_authenticated = False

# Use both logged_in and user_authenticated for double verification
if not st.session_state.logged_in and not st.session_state.user_authenticated:
    st.subheader("Admin Login")
    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submit_button = st.form_submit_button("Login")
        
        if submit_button:
            if email == "jayanth@leadmsc.com" and password == "1234":
                st.session_state.logged_in = True
                st.session_state.user_authenticated = True
                st.success("Logged in!")
                st.rerun()
            else:
                st.error("Invalid credentials.")
    st.stop()

# Dashboard View
st.sidebar.title("Admin Panel")
page = st.sidebar.selectbox("Choose a page", ["Live Tracker", "Register Member", "Members of MSC", "Reports", "Debug Info"])

# Add logout button in sidebar
st.sidebar.divider()
if st.sidebar.button("🚪 Logout"):
    st.session_state.logged_in = False
    st.session_state.user_authenticated = False
    st.success("Logged out successfully!")
    st.rerun()

# Live Tracker Page
if page == "Live Tracker":
    st.header("Live Attendance & Security Tracker")
    st.write("Click 'Start Camera' to begin real-time face tracking.")
    
    # Initialize session state for UI messages
    if 'last_ui_message' not in st.session_state:
        st.session_state.last_ui_message = ""
    if 'message_count' not in st.session_state:
        st.session_state.message_count = 0
    
    col1, col2 = st.columns(2)
    with col1:
        start_camera = st.button("Start Camera")
    with col2:
        stop_camera = st.button("Stop Camera")
    
    # Status display
    status_placeholder = st.empty()
    frame_placeholder = st.empty()
    debug_placeholder = st.empty()  # Add debug information display
    
    if start_camera:
        st.write("Camera is running...")
        cap = cv2.VideoCapture(0)
        frame_count = 0
        
        while cap.isOpened() and not stop_camera:
            ret, frame = cap.read()
            if not ret:
                break
                
            # Process frame for face recognition and attendance logging
            recognized_ids = core_logic.process_frame_and_log(frame, st.session_state.known_faces, st.session_state.known_ids)
            
            # Display frame with bounding boxes
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_frame)
            
            # Draw rectangles around detected faces
            for (top, right, bottom, left) in face_locations:
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            
            # Show recognition status (only when there's actual recognition)
            if recognized_ids:
                status_message = f"✅ Recognized: {', '.join(recognized_ids)}"
                if status_message != st.session_state.last_ui_message:
                    status_placeholder.success(status_message)
                    st.session_state.last_ui_message = status_message
                    st.session_state.message_count += 1
            
            # Show debug information
            debug_info = f"Faces detected: {len(face_locations)} | Frame: {frame_count} | Known faces: {len(st.session_state.known_faces)}"
            debug_placeholder.info(debug_info)
            
            frame_placeholder.image(frame, channels="BGR")
            time.sleep(0.1)
            frame_count += 1
            
        cap.release()
        st.write("Camera stopped.")
        if st.session_state.message_count > 0:
            st.write(f"Total recognitions logged: {st.session_state.message_count}")

# Register Member Page
if page == "Register Member":
    st.header("Register New Member")
    
    # Show current member count
    try:
        member_count = core_logic.members_collection.count_documents({})
        st.info(f"📊 Currently registered members: {member_count}")
    except Exception as e:
        st.warning("⚠️ Could not load member count")
    
    # Initialize session state for camera
    if 'camera_photo_taken' not in st.session_state:
        st.session_state.camera_photo_taken = None
    if 'photo_method' not in st.session_state:
        st.session_state.photo_method = "Upload File"
    if 'registration_success' not in st.session_state:
        st.session_state.registration_success = False
    if 'clear_form' not in st.session_state:
        st.session_state.clear_form = False
    
    # Photo method selection (outside form)
    st.subheader("📷 Choose Photo Method")
    photo_method = st.radio(
        "How would you like to provide the photo?",
        ["Upload File", "Take Photo with Camera"],
        horizontal=True
    )
    
    # Camera section (outside form to work properly)
    camera_photo = None
    if photo_method == "Take Photo with Camera":
        st.write("📸 **Camera Photo Capture**")
        st.info("💡 Make sure your camera is working and you're in good lighting")
        
        camera_photo = st.camera_input("Take a photo for registration")
        
        if camera_photo is not None:
            st.session_state.camera_photo_taken = camera_photo
            st.success("✅ Photo captured successfully!")
            st.image(camera_photo, caption="Your captured photo", width=300)
        elif st.session_state.camera_photo_taken is not None:
            st.success("✅ Photo captured successfully!")
            st.image(st.session_state.camera_photo_taken, caption="Your captured photo", width=300)
    
    # Registration form
    st.subheader("📝 Member Information")
    
    # Clear form fields if registration was successful
    if st.session_state.get('clear_form', False):
        st.session_state.camera_photo_taken = None
        st.session_state.registration_success = False
        st.session_state.clear_form = False
    
    with st.form("register_form", clear_on_submit=True):
        name = st.text_input("Full Name")
        student_id = st.text_input("Student ID")
        
        # File upload option
        photo = None
        if photo_method == "Upload File":
            photo = st.file_uploader("Select Photo File", type=["jpg", "png", "jpeg"])
            if photo:
                st.image(photo, caption="Uploaded photo", width=300)
        
        submit_button = st.form_submit_button("🎯 Register Member", use_container_width=True)
        
        # Handle form submission
        if submit_button:
            if not name or not student_id:
                st.error("❌ Please fill in both name and student ID.")
            elif photo_method == "Upload File" and not photo:
                st.error("❌ Please upload a photo file.")
            elif photo_method == "Take Photo with Camera" and st.session_state.camera_photo_taken is None:
                st.error("❌ Please take a photo using the camera above.")
            else:
                # Process the photo
                try:
                    with st.spinner("🔄 Processing registration..."):
                        # Create temp directory if it doesn't exist
                        if not os.path.exists("temp"):
                            os.makedirs("temp")
                        
                        photo_path = f"temp/{student_id}.jpg"
                        
                        if photo_method == "Upload File" and photo:
                            # Save uploaded file
                            with open(photo_path, "wb") as f:
                                f.write(photo.getbuffer())
                        elif photo_method == "Take Photo with Camera" and st.session_state.camera_photo_taken:
                            # Save camera photo
                            with open(photo_path, "wb") as f:
                                f.write(st.session_state.camera_photo_taken.getbuffer())
                        
                        # Register the member
                        success = core_logic.register_member_local(name, student_id, photo_path)
                        
                        if success:
                            # Refresh known faces
                            st.session_state.known_faces, st.session_state.known_ids = core_logic.load_known_faces()
                            st.success(f"🎉 Member '{name}' registered successfully!")
                            st.balloons()
                            
                            # Set flags to clear form on next rerun
                            st.session_state.registration_success = True
                            st.session_state.clear_form = True
                            
                            # Clear camera photo immediately
                            st.session_state.camera_photo_taken = None
                            
                            # Trigger rerun to clear the form
                            time.sleep(1)  # Brief delay to show success message
                            st.rerun()
                        else:
                            # Check specific reasons for failure
                            existing_member = core_logic.members_collection.find_one({"studentId": student_id})
                            if existing_member:
                                st.error(f"❌ Student ID '{student_id}' is already registered!")
                            elif os.path.exists(f"faces/{student_id}.npy"):
                                st.error(f"❌ Face encoding for '{student_id}' already exists!")
                            else:
                                st.error("❌ Registration failed. Please ensure the photo contains a clear face and try again.")
                        
                        # Clean up temp file
                        if os.path.exists(photo_path):
                            os.remove(photo_path)
                            
                except Exception as e:
                    st.error(f"❌ Error during registration: {e}")
                    # Clean up temp file in case of error
                    if os.path.exists(f"temp/{student_id}.jpg"):
                        os.remove(f"temp/{student_id}.jpg")
    
    # Show success message and reset button if registration was successful
    if st.session_state.get('registration_success', False):
        st.success("✅ Registration completed successfully!")
        if st.button("➕ Register Another Member", type="primary", use_container_width=True):
            # Reset all registration-related session state
            st.session_state.camera_photo_taken = None
            st.session_state.registration_success = False
            st.session_state.clear_form = False
            st.rerun()
    
    # Instructions section
    st.divider()
    st.subheader("ℹ️ Registration Instructions")
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**📁 Upload File:**")
        st.write("• Select a clear photo from your device")
        st.write("• Supported formats: JPG, PNG, JPEG")
        st.write("• Make sure the face is clearly visible")
    
    with col2:
        st.write("**📷 Take Photo:**")
        st.write("• Allow camera access when prompted")
        st.write("• Ensure good lighting")
        st.write("• Look directly at the camera")
        st.write("• Click the camera button to capture")

# Members of MSC Page
if page == "Members of MSC":
    st.header("👥 Members of MSC")
    st.write("Complete list of all registered lab members")
    
    try:
        # Get all members from MongoDB
        all_members = list(core_logic.members_collection.find())
        
        if len(all_members) == 0:
            st.info("📝 No members registered yet. Use the 'Register Member' page to add members.")
        else:
            st.success(f"📊 Total Members: {len(all_members)}")
            
            # Create a nice table display
            col1, col2, col3 = st.columns([2, 3, 3])
            
            with col1:
                st.write("**Student ID**")
            with col2:
                st.write("**Name**")
            with col3:
                st.write("**Last Login Time**")
            
            st.divider()
            
            # Display each member
            for i, member in enumerate(all_members, 1):
                col1, col2, col3 = st.columns([2, 3, 3])
                
                with col1:
                    st.write(f"`{member.get('studentId', 'N/A')}`")
                
                with col2:
                    st.write(member.get('name', 'N/A'))
                
                with col3:
                    # Get the last login time from attendance records
                    student_id = member.get('studentId')
                    if student_id:
                        # First check if there's an active session with lastSeen
                        active_session = core_logic.attendance_collection.find_one(
                            {"studentId": student_id, "checkOut": None}
                        )
                        
                        if active_session and active_session.get('lastSeen'):
                            # User is currently in lab, show last seen time
                            last_login = active_session['lastSeen'].strftime('%Y-%m-%d %H:%M:%S')
                            st.write(f"{last_login}")
                        else:
                            # User is not currently in lab, check most recent attendance record
                            last_attendance = core_logic.attendance_collection.find_one(
                                {"studentId": student_id}, 
                                sort=[("checkIn", -1)]
                            )
                            if last_attendance:
                                # Check if this record has lastSeen, otherwise use checkIn
                                if last_attendance.get('lastSeen'):
                                    last_login = last_attendance['lastSeen'].strftime('%Y-%m-%d %H:%M:%S')
                                    st.write(f"⚪ {last_login}")
                                elif last_attendance.get('checkIn'):
                                    last_login = last_attendance['checkIn'].strftime('%Y-%m-%d %H:%M:%S')
                                    st.write(f"⚪ {last_login}")
                                else:
                                    st.write("❌ Never logged in")
                            else:
                                st.write("❌ Never logged in")
                    else:
                        st.write("❌ No data")
                
                # Add a subtle separator between members
                if i < len(all_members):
                    st.write("")
                
    except Exception as e:
        st.error(f"❌ Error loading member data: {e}")
        st.write("Please check your database connection.")

# Reports Page
if page == "Reports":
    st.header("Attendance & Security Reports")
    
    # Real-time occupancy in table format
    st.subheader("Live Occupancy")
    try:
        members_in_lab = list(core_logic.attendance_collection.find({"checkOut": None}).sort("checkIn", -1))
        
        if len(members_in_lab) == 0:
            st.info(" No members currently in the lab")
        else:
            st.success(f"👥 Currently in lab: {len(members_in_lab)} member(s)")
            
            # Create table data
            table_data = []
            for member in members_in_lab:
                name = member.get('name', 'Unknown')
                student_id = member.get('studentId', 'N/A')
                check_in_time = member.get('checkIn')
                last_seen_time = member.get('lastSeen', check_in_time)  # Use lastSeen if available, fallback to checkIn
                
                if check_in_time:
                    # Calculate duration in lab based on check-in time
                    duration = datetime.now() - check_in_time
                    hours = int(duration.total_seconds() // 3600)
                    minutes = int((duration.total_seconds() % 3600) // 60)
                    duration_str = f"{hours}h {minutes}m"
                    
                    # Show last seen time if available
                    display_time = last_seen_time if last_seen_time else check_in_time
                    
                    table_data.append({
                        "👤 Name": name,
                        "🆔 Student ID": student_id,
                        "🕐 Check-in Time": check_in_time.strftime('%Y-%m-%d %H:%M:%S'),
                        "👁️ Last Seen": display_time.strftime('%Y-%m-%d %H:%M:%S'),
                        "⏱️ Duration": duration_str
                    })
            
            if table_data:
                # Display as table
                import pandas as pd
                df = pd.DataFrame(table_data)
                st.dataframe(df, use_container_width=True, hide_index=True)
                
                # Add manual check-out section
                st.divider()
                st.subheader("🚪 Manual Check-Out")
                
                # Get list of people currently in lab for check-out dropdown
                current_members = [f"{member.get('name')} ({member.get('studentId')})" for member in members_in_lab]
                
                if current_members:
                    selected_member = st.selectbox("Select member to check out:", current_members)
                    if st.button("🚪 Check Out Selected Member"):
                        # Extract student ID from selection
                        student_id = selected_member.split('(')[1].split(')')[0]
                        
                        # Perform manual check-out
                        success = core_logic.manual_checkout(student_id)
                        if success:
                            st.success(f"✅ Successfully checked out: {selected_member}")
                            st.rerun()
                        else:
                            st.error("❌ Failed to check out member")
                else:
                    st.info("ℹ️ No members currently checked in")
                
                # Add check-out all button
                st.divider()
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("🚪 Check Out All Members", type="secondary"):
                        success_count = core_logic.checkout_all_users()
                        if success_count > 0:
                            st.success(f"✅ Successfully checked out {success_count} member(s)")
                            st.rerun()
                        else:
                            st.info("ℹ️ No members were checked in")
                
                with col2:
                    st.write(f"**Auto check-out time:** {core_logic.AUTO_CHECKOUT_MINUTES} minutes")
                    if st.button("⚙️ Run Auto Check-Out Now"):
                        core_logic.auto_checkout_inactive_users()
                        st.success("✅ Auto check-out completed")
                        st.rerun()
    except Exception as e:
        st.error(f"❌ Error loading occupancy data: {e}")

    st.divider()
    
    # Check-out Statistics
    st.subheader("📊 Check-Out Statistics")
    try:
        # Get various check-out statistics
        total_sessions = core_logic.attendance_collection.count_documents({})
        active_sessions = core_logic.attendance_collection.count_documents({"checkOut": None})
        completed_sessions = core_logic.attendance_collection.count_documents({"checkOut": {"$ne": None}})
        auto_checkouts = core_logic.attendance_collection.count_documents({"autoCheckOut": True})
        manual_checkouts = core_logic.attendance_collection.count_documents({"manualCheckOut": True})
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Sessions", total_sessions)
        with col2:
            st.metric("Active Sessions", active_sessions)
        with col3:
            st.metric("Completed Sessions", completed_sessions)
        with col4:
            completion_rate = f"{(completed_sessions/total_sessions*100):.1f}%" if total_sessions > 0 else "0%"
            st.metric("Completion Rate", completion_rate)
        
        # Check-out method breakdown
        if completed_sessions > 0:
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Auto Check-outs", auto_checkouts)
            with col2:
                st.metric("Manual Check-outs", manual_checkouts)
                
    except Exception as e:
        st.error(f"❌ Error loading checkout statistics: {e}")
    
    st.divider()
    
    # Weekly attendance report
    st.subheader("Weekly Attendance Report")
    try:
        start_of_week = datetime.now() - timedelta(days=datetime.now().weekday())
        pipeline = [
            {"$match": {"checkIn": {"$gte": start_of_week}}},
            {"$group": {
                "_id": "$studentId",
                "totalHours": {"$sum": {"$divide": [{"$subtract": [{"$ifNull": ["$checkOut", datetime.now()]}, "$checkIn"]}, 3600000]}}
            }},
            {"$lookup": {
                "from": "members",
                "localField": "_id",
                "foreignField": "studentId",
                "as": "memberInfo"
            }}
        ]
        weekly_hours = list(core_logic.attendance_collection.aggregate(pipeline))
        
        if len(weekly_hours) == 0:
            st.info("📅 No attendance records for this week")
        else:
            for report in weekly_hours:
                name = report["memberInfo"][0]["name"] if report["memberInfo"] else report["_id"]
                hours = report["totalHours"]
                
                col1, col2, col3 = st.columns([3, 2, 1])
                with col1:
                    st.write(f"**{name}**")
                with col2:
                    st.write(f"{hours:.2f} hours")
                with col3:
                    if hours >= 8:
                        st.success("✅ Compliant")
                    else:
                        st.warning("❌ Non-compliant")
    except Exception as e:
        st.error(f"❌ Error loading weekly report: {e}")
    
    st.divider()
            
    # Unknown person alerts
    st.subheader("🚨 Unknown Person Alerts")
    try:
        unknowns = list(core_logic.unknowns_collection.find().sort("timestamp", -1).limit(10))
        
        if len(unknowns) == 0:
            st.info("✅ No unknown person alerts")
        else:
            st.warning(f"⚠️ {len(unknowns)} recent unknown person detection(s)")
            
            # Display unknown person images in columns
            cols = st.columns(3)
            for i, alert in enumerate(unknowns):
                with cols[i % 3]:
                    try:
                        image_path = alert["imageUrl"]
                        # Convert to absolute path if needed
                        if not os.path.isabs(image_path):
                            image_path = os.path.join(os.getcwd(), image_path)
                            
                        print(f"Looking for image at: {image_path}")  # Debug print
                        
                        if os.path.exists(image_path):
                            st.image(image_path, 
                                   caption=f"Unknown at {alert['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}", 
                                   width=200)
                        else:
                            st.write(f"⚠️ Image not found: {image_path}")
                            st.write(f"Timestamp: {alert['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}")
                    except Exception as img_error:
                        st.write(f"❌ Error loading image: {img_error}")
                        st.write(f"Image path: {alert.get('imageUrl', 'N/A')}")
                        st.write(f"Timestamp: {alert['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}")
    except Exception as e:
        st.error(f"❌ Error loading unknown person alerts: {e}")
        print(f"Error details: {e}")  # Debug print

# Debug Info Page
if page == "Debug Info":
    st.header("🔧 System Debug Information")
    
    # System Status
    st.subheader("📊 System Status")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("MongoDB Status", "✅ Connected" if core_logic.db is not None else "❌ Disconnected")
        st.metric("Known Faces", len(st.session_state.get('known_faces', [])))
    
    with col2:
        faces_dir_exists = os.path.exists("faces")
        st.metric("Faces Directory", "✅ Exists" if faces_dir_exists else "❌ Missing")
        if faces_dir_exists:
            face_files = [f for f in os.listdir("faces") if f.endswith(".npy")]
            st.metric("Face Files", len(face_files))
    
    with col3:
        unknowns_dir_exists = os.path.exists("unknowns")
        st.metric("Unknowns Directory", "✅ Exists" if unknowns_dir_exists else "❌ Missing")
        if unknowns_dir_exists:
            unknown_files = [f for f in os.listdir("unknowns") if f.endswith(".jpg")]
            st.metric("Unknown Images", len(unknown_files))
    
    st.divider()
    
    # Database Collections Info
    st.subheader("🗄️ Database Collections")
    if core_logic.db is not None:
        try:
            members_count = core_logic.members_collection.count_documents({})
            attendance_count = core_logic.attendance_collection.count_documents({})
            unknowns_count = core_logic.unknowns_collection.count_documents({})
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Members", members_count)
            with col2:
                st.metric("Attendance Records", attendance_count)
            with col3:
                st.metric("Unknown Alerts", unknowns_count)
                
        except Exception as e:
            st.error(f"Error accessing database: {e}")
    
    st.divider()
    
    # Face Recognition Settings
    st.subheader("🔍 Face Recognition Settings")
    st.write(f"**Recognition Cooldown**: {core_logic.RECOGNITION_COOLDOWN} seconds")
    st.write(f"**Unknown Detection Cooldown**: {core_logic.UNKNOWN_COOLDOWN} seconds")
    st.write(f"**Auto Checkout Time**: {core_logic.AUTO_CHECKOUT_MINUTES} minutes")
    
    st.divider()
    
    # Test Face Recognition
    st.subheader("🧪 Test Face Recognition")
    if st.button("🔄 Reload Face Encodings"):
        st.session_state.known_faces, st.session_state.known_ids = core_logic.load_known_faces()
        st.success("Face encodings reloaded!")
        st.rerun()
    
    # Show loaded face IDs
    if st.session_state.get('known_ids'):
        st.write("**Loaded Face IDs:**")
        for idx, face_id in enumerate(st.session_state.known_ids):
            st.write(f"{idx+1}. {face_id}")
    
    st.divider()
    
    # Recent Unknown Person Images
    st.subheader("📸 Recent Unknown Images")
    if unknowns_dir_exists:
        unknown_files = sorted([f for f in os.listdir("unknowns") if f.endswith(".jpg")], reverse=True)[:6]
        if unknown_files:
            cols = st.columns(3)
            for idx, filename in enumerate(unknown_files):
                with cols[idx % 3]:
                    image_path = os.path.join("unknowns", filename)
                    try:
                        st.image(image_path, caption=filename, width=200)
                    except Exception as e:
                        st.write(f"❌ Error loading {filename}: {e}")
        else:
            st.info("No unknown person images found")
    
    # Database Cleanup Tools
    st.divider()
    st.subheader("🧹 Database Tools")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑️ Clear All Unknown Alerts"):
            try:
                result = core_logic.unknowns_collection.delete_many({})
                st.success(f"Cleared {result.deleted_count} unknown alerts from database")
                st.rerun()
            except Exception as e:
                st.error(f"Error clearing unknown alerts: {e}")
    
    with col2:
        if st.button("🔄 Force Auto Checkout"):
            try:
                core_logic.auto_checkout_inactive_users()
                st.success("Auto checkout completed!")
                st.rerun()
            except Exception as e:
                st.error(f"Error during auto checkout: {e}")