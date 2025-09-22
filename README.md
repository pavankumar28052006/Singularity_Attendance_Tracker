# 🔬 MSC Lab Attendance & Security Tracker

An AI-powered face recognition system for automatic lab attendance tracking and security monitoring.

## 🌟 Features

- **🎯 Real-time Face Recognition**: Automatic member identification using computer vision
- **📊 Live Attendance Tracking**: Real-time check-in/check-out with duration monitoring
- **🛡️ Security Monitoring**: Unknown person detection and alert system
- **📱 User-friendly Interface**: Modern web-based dashboard with MSC branding
- **⚙️ Smart Management**: Auto check-out, manual controls, and comprehensive reporting
- **📈 Analytics Dashboard**: Weekly reports, occupancy statistics, and member insights

## 🚀 Technology Stack

- **Backend**: Python with OpenCV and face_recognition
- **Database**: MongoDB Atlas (cloud-based)
- **Frontend**: Streamlit web framework
- **Computer Vision**: Real-time face detection and recognition
- **UI/UX**: Custom CSS with MSC community branding

## 📋 Prerequisites

- Python 3.8+
- Webcam/Camera
- MongoDB Atlas account
- CMake (for face_recognition library)

## ⚙️ Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd smart-lab-tracker
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   # or
   source venv/bin/activate  # Linux/Mac
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Setup**
   - Create `.env` file in the root directory
   - Add your MongoDB connection string:
     ```
     MONGO_URI=your_mongodb_connection_string
     ```

5. **Run the application**
   ```bash
   streamlit run app.py
   ```

## 🔧 Configuration

### Admin Credentials
- **Email**: `jayanth@headmsc.com`
- **Password**: `1234`

*Change these credentials in the code before production deployment.*

### Auto Check-out Settings
- **Default**: 30 minutes of inactivity
- **Configurable**: Modify `AUTO_CHECKOUT_MINUTES` in `core_logic.py`

## 📖 Usage

1. **Admin Login**: Access the system using admin credentials
2. **Register Members**: Add new members with photos (upload or camera capture)
3. **Live Tracking**: Monitor real-time lab occupancy
4. **View Reports**: Check attendance statistics and unknown person alerts
5. **Manage Members**: View all registered members and their activity

## 📁 Project Structure

```
smart-lab-tracker/
├── app.py              # Main Streamlit application
├── core_logic.py       # Face recognition and database logic
├── requirements.txt    # Python dependencies
├── .env               # Environment variables (create this)
├── .gitignore         # Git ignore rules
├── faces/             # Encoded face data (auto-created)
├── temp/              # Temporary file storage (auto-created)
└── unknowns/          # Unknown person images (auto-created)
```

## 🔐 Security Features

- **Face Encoding**: Stores mathematical representations, not actual photos
- **Unknown Detection**: Automatically captures and logs unauthorized persons
- **Admin Authentication**: Secure login system
- **Duplicate Prevention**: Prevents registration of existing members

## 📊 Database Schema

### Members Collection
```javascript
{
  "_id": ObjectId,
  "name": "String",
  "studentId": "String",
  "registrationDate": ISODate
}
```

### Attendance Collection
```javascript
{
  "_id": ObjectId,
  "studentId": "String",
  "name": "String",
  "checkIn": ISODate,
  "checkOut": ISODate | null,
  "lastSeen": ISODate,
  "autoCheckOut": Boolean,
  "manualCheckOut": Boolean
}
```

### Unknowns Collection
```javascript
{
  "_id": ObjectId,
  "timestamp": ISODate,
  "imageUrl": "String"
}
```

## 🎨 Customization

The application features MSC community branding with custom colors:
- **Primary**: #2E86AB
- **Secondary**: #A23B72
- **Accent**: #F18F01

Modify the CSS variables in `app.py` to match your organization's branding.

## 🔍 Troubleshooting

### Common Issues

1. **CMake Error**: Install Visual Studio Build Tools or CMake separately
2. **Camera Access**: Ensure webcam permissions are granted
3. **Face Recognition Issues**: Ensure good lighting and clear face visibility
4. **Database Connection**: Verify MongoDB URI and network connectivity

### Debug Features

Use the "Debug Info" page in the admin panel to:
- Check system status
- Verify face encodings
- Monitor recognition performance
- View detailed logs

## 📈 Performance Tips

- **Lighting**: Ensure good lighting for better face recognition
- **Camera Position**: Position camera at eye level for optimal detection
- **Database**: Use MongoDB Atlas for better performance and scalability
- **Cooldown**: Adjust recognition cooldown based on your needs

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Team

Developed by the MSC Community for efficient lab management and security.

## 📞 Support

For support and questions:
- Create an issue in this repository
- Contact: [Your Email]
- MSC Community: [Your Website]

---

**MSC Lab Tracker** - *Where Technology Meets Intelligence, Security Meets Convenience* 🚀