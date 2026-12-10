from getpass import getpass

from database import SessionLocal
from models import User
from auth import hash_password


db = SessionLocal()

try:
    email = input("Enter admin email: ").strip().lower()

    existing_user = db.query(User).filter(
        User.email == email
    ).first()

    if existing_user:
        print("This email is already registered.")
    else:
        password = getpass("Enter admin password: ")

        if len(password) < 8:
            print("Password must contain at least 8 characters.")
        else:
            admin = User(
                email=email,
                password_hash=hash_password(password),
                role="ADMIN"
            )

            db.add(admin)
            db.commit()

            print("Admin account created successfully!")

except Exception as e:
    db.rollback()
    print("Error:", e)

finally:
    db.close()
    