"""
Database initialization script.
Run this to create all tables in the database.
"""

from app.db.session import engine
from app.db.base import Base
from app.models import user, analysis, subscription


def init_db():
    """Create all tables in the database."""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")
    print("\nTables created:")
    print("  - users")
    print("  - analyses")
    print("  - subscriptions")


if __name__ == "__main__":
    init_db()
