"""
Database models and configuration for the Todo application.

This module defines the SQLAlchemy models and database configuration
for the Todo service, including the Todo model and database session management.
"""
from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

# Get the absolute path to the project root directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Database configuration
# Using SQLite for simplicity, but can be easily switched to other databases
DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'todos.db')}"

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


class Todo(Base):
    """
    Todo model representing a task in the todo list.
    
    Attributes:
        id (int): Primary key
        title (str): Short title/name of the todo item (max 100 chars)
        description (str, optional): Detailed description of the todo item (max 500 chars)
        completed (bool): Flag indicating if the todo is completed (default: False)
        created_at (datetime): Timestamp when the todo was created (auto-generated)
        updated_at (datetime): Timestamp when the todo was last updated (auto-updated)
    """
    __tablename__ = "todos"
    
    id = Column(Integer, primary_key=True, index=True, doc="Primary key identifier")
    title = Column(String(100), nullable=False, doc="Short title of the todo item")
    description = Column(String(500), nullable=True, doc="Detailed description of the todo")
    completed = Column(Boolean, default=False, doc="Completion status of the todo")
    created_at = Column(DateTime, default=datetime.utcnow, doc="Creation timestamp")
    updated_at = Column(
        DateTime, 
        default=datetime.utcnow, 
        onupdate=datetime.utcnow,
        doc="Last update timestamp"
    )

    def __repr__(self) -> str:
        """String representation of the Todo item."""
        return f"<Todo(id={self.id}, title='{self.title}', completed={self.completed})>"


def init_db():
    """
    Initialize the database by creating all tables.
    
    This function creates all tables defined in the models if they don't exist.
    It should be called when the application starts.
    """
    try:
        Base.metadata.create_all(bind=engine)
        print("Database tables created successfully")
    except Exception as e:
        print(f"Error creating database tables: {e}")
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
            todos = db.query(Todo).all()
            return todos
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
