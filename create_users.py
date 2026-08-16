from database import SessionLocal
from models import User
from passlib.context import CryptContext


pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


db = SessionLocal()


# ==========================================
# Create Admin
# ==========================================

admin = User(
    username="admin",
    password=pwd_context.hash("Admin@123"),
    role="admin"
)


# ==========================================
# Create Normal User
# ==========================================

user = User(
    username="user",
    password=pwd_context.hash("User@123"),
    role="user"
)


# ==========================================
# Save Users
# ==========================================

db.add(admin)
db.add(user)

db.commit()

db.close()

print("Users created successfully!")