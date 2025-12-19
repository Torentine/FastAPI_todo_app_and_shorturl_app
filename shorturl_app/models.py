"""
Database models and configuration for the URL Shortener service.

This module defines the SQLAlchemy models and database configuration
for the URL shortener service, including the URL model and database session management.
"""
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
import string
import random

# Get the absolute path to the project root directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Database configuration
# Using SQLite for simplicity, but can be easily switched to other databases
DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'urls.db')}"

# Create SQLAlchemy engine with connection pooling
# check_same_thread=False is SQLite specific to allow multiple threads to access the DB
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    pool_pre_ping=True,  # Enable connection health checks
    pool_recycle=300,    # Recycle connections after 5 minutes
)

# Session factory for creating database sessions
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for all models
Base = declarative_base()


class URL(Base):
    """
    URL model for storing URL mappings and statistics.

    Attributes:
        id (int): Primary key
        original_url (str): The original long URL
        short_id (str): The short identifier for the URL (unique)
        created_at (datetime): When the short URL was created
        clicks (int): Number of times the short URL was accessed
        last_accessed (datetime, optional): When the short URL was last accessed
    """
    __tablename__ = "urls"

    id = Column(Integer, primary_key=True, index=True, doc="Primary key identifier")
    original_url = Column(Text, nullable=False, doc="The original long URL")
    short_id = Column(
        String(10), 
        unique=True, 
        index=True, 
        nullable=False,
        doc="Short identifier for the URL"
    )
    created_at = Column(
        DateTime, 
        server_default=func.now(),
        doc="Timestamp when the short URL was created"
    )
    clicks = Column(
        Integer, 
        default=0,
        doc="Number of times the short URL has been accessed"
    )
    last_accessed = Column(
        DateTime, 
        nullable=True,
        doc="Timestamp of the last access to the short URL"
    )

    def __repr__(self) -> str:
        """String representation of the URL mapping."""
        return f"<URL(short_id='{self.short_id}', original='{self.original_url[:30]}...')>"


def init_db():
    """
    Initialize the database by creating all tables.
    
    This function creates all tables defined in the models if they don't exist.
    It should be called when the application starts.
    """
    try:
        Base.metadata.create_all(bind=engine)
        print("URL database tables created successfully")
    except Exception as e:
        print(f"Error creating URL database tables: {e}")
        raise


def get_db():
    """
    Dependency function that yields database sessions.
    
    Yields:
        Session: A SQLAlchemy database session
        
    Example:
        ```python
        def some_endpoint(db: Session = Depends(get_db)):
            # Use the database session
            urls = db.query(URL).all()
            return urls
        ```
    """
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        # Rollback in case of any database errors
        db.rollback()
        raise
    finally:
        # Always close the session to return it to the connection pool
        db.close()


def generate_short_id(length: int = 6) -> str:
    """
    Generate a random short ID for URLs.
    
    Args:
        length (int): Length of the generated ID (default: 6)
        
    Returns:
        str: A random string of alphanumeric characters
    """
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))