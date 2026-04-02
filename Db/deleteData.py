from sqlalchemy.orm import Session
from Db.connection import SessionLocal
from Db.models import User, Content, ContentChunk, ContentSummary


def delete_all_data():
    db: Session = SessionLocal()

    try:
        # Step 1: Delete child tables first
        db.query(ContentChunk).delete()
        db.query(ContentSummary).delete()

        # Step 2: Delete parent table
        db.query(Content).delete()

        db.commit()
        print("✅ All data deleted successfully")

    except Exception as e:
        db.rollback()
        print("❌ Error:", e)
    
    finally:
        db.close()

if __name__ == "__main__":
    delete_all_data()