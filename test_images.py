# Test script to check image paths and database entries
import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

# Connect to MongoDB
try:
    client = MongoClient(os.getenv("MONGO_URI"))
    db = client.smart_lab
    unknowns_collection = db.unknowns
    print("MongoDB connected successfully!")
except Exception as e:
    print(f"Error connecting to MongoDB: {e}")
    exit(1)

print("\n=== CHECKING UNKNOWN PERSON IMAGES ===")

# Check unknowns directory
unknowns_dir = "unknowns"
if os.path.exists(unknowns_dir):
    image_files = [f for f in os.listdir(unknowns_dir) if f.endswith(('.jpg', '.jpeg', '.png'))]
    print(f"Found {len(image_files)} image files in unknowns directory:")
    for img in sorted(image_files)[-5:]:  # Show last 5
        full_path = os.path.join(unknowns_dir, img)
        file_size = os.path.getsize(full_path)
        print(f"  - {img} ({file_size} bytes)")
else:
    print("Unknowns directory does not exist!")

print("\n=== CHECKING DATABASE ENTRIES ===")

# Check database entries
try:
    unknowns = list(unknowns_collection.find().sort("timestamp", -1).limit(5))
    print(f"Found {len(unknowns)} unknown person records in database:")
    
    for unknown in unknowns:
        image_path = unknown.get('imageUrl', 'N/A')
        timestamp = unknown.get('timestamp', 'N/A')
        
        # Check if file exists
        exists = os.path.exists(image_path) if image_path != 'N/A' else False
        
        print(f"  - Timestamp: {timestamp}")
        print(f"    Path: {image_path}")
        print(f"    Exists: {'✅' if exists else '❌'}")
        print()

except Exception as e:
    print(f"Error querying database: {e}")

print("\n=== CHECKING PATH FORMATS ===")
# Check if paths are relative or absolute
current_dir = os.getcwd()
print(f"Current working directory: {current_dir}")

if unknowns:
    sample_path = unknowns[0].get('imageUrl', '')
    print(f"Sample database path: {sample_path}")
    print(f"Is absolute path: {os.path.isabs(sample_path)}")
    
    if not os.path.isabs(sample_path):
        full_path = os.path.join(current_dir, sample_path)
        print(f"Full path would be: {full_path}")
        print(f"Full path exists: {os.path.exists(full_path)}")