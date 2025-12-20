"""
Todo API Router for the Todo API.

This module defines the FastAPI application and router for the Todo API service.
"""
from fastapi import FastAPI, APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field

from .models import Todo, get_db, init_db

# Initialize the database tables
init_db()

# Create FastAPI application
app = FastAPI(
    title="Todo API",
    description="API for managing todo items",
    version="1.0.0",
    openapi_url="/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Create a FastAPI router
router = APIRouter()

# Pydantic models
class TodoBase(BaseModel):
    title: str = Field(..., max_length=100, description="The title of the todo item")
    description: Optional[str] = Field(
        None, 
        max_length=500, 
        description="Detailed description of the todo item"
    )
    completed: bool = Field(
        False, 
        description="Completion status of the todo item"
    )

class TodoCreate(TodoBase):
    """Model for creating a new todo item."""
    pass

class TodoResponse(TodoBase):
    """Response model for todo items with read-only fields."""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True
        schema_extra = {
            "example": {
                "id": 1,
                "title": "Buy groceries",
                "description": "Milk, eggs, bread",
                "completed": False,
                "created_at": "2023-01-01T12:00:00",
                "updated_at": "2023-01-01T12:00:00"
            }
        }

# Route handlers
@router.post(
    "",
    response_model=TodoResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new todo item",
    response_description="The created todo item"
)
async def create_item(
    todo: TodoCreate, 
    db: Session = Depends(get_db)
):
    """Create a new todo item."""
    try:
        db_todo = Todo(**todo.dict())
        db.add(db_todo)
        db.commit()
        db.refresh(db_todo)
        return db_todo
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating todo: {str(e)}"
        )

@router.get(
    "",
    response_model=List[TodoResponse],
    summary="Get all todo items",
    response_description="A list of all todo items"
)
async def read_items(
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(100, le=100, description="Maximum number of items to return"),
    db: Session = Depends(get_db)
):
    """Retrieve a paginated list of todo items."""
    return db.query(Todo).offset(skip).limit(limit).all()

@router.get(
    "/{item_id}",
    response_model=TodoResponse,
    summary="Get a todo item by ID",
    responses={
        200: {"description": "The requested todo item"},
        404: {"description": "Todo item not found"}
    }
)
async def read_item(
    item_id: int,
    db: Session = Depends(get_db)
):
    """Retrieve a specific todo item by ID."""
    db_todo = db.query(Todo).filter(Todo.id == item_id).first()
    if db_todo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID {item_id} not found"
        )
    return db_todo

@router.put(
    "/{item_id}",
    response_model=TodoResponse,
    summary="Update a todo item by ID",
    responses={
        200: {"description": "The updated todo item"},
        404: {"description": "Todo item not found"}
    }
)
async def update_item(
    item_id: int,
    todo: TodoCreate,
    db: Session = Depends(get_db)
):
    """Update an existing todo item."""
    db_todo = db.query(Todo).filter(Todo.id == item_id).first()
    if not db_todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID {item_id} not found"
        )
    
    try:
        update_data = todo.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_todo, key, value)
        
        db.commit()
        db.refresh(db_todo)
        return db_todo
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating todo: {str(e)}"
        )

@router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a todo item by ID",
    responses={
        204: {"description": "Todo item successfully deleted"},
        404: {"description": "Todo item not found"}
    }
)
async def delete_item(
    item_id: int,
    db: Session = Depends(get_db)
):
    """Delete a todo item by ID."""
    db_todo = db.query(Todo).filter(Todo.id == item_id).first()
    if not db_todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID {item_id} not found"
        )
    
    try:
        db.delete(db_todo)
        db.commit()
        return None
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting todo: {str(e)}"
        )

# Include the router with the /items prefix
app.include_router(router, prefix="/items")

# Root endpoint
@app.get("/")
async def root():
    return {
        "service": "Todo API Service",
        "status": "running",
        "docs": "/docs"
    }


@router.post(
    "", 
    response_model=TodoResponse, 
    status_code=status.HTTP_201_CREATED,
    summary="Create a new todo item",
    response_description="The created todo item"
)
async def create_item(
    todo: TodoCreate, 
    db: Session = Depends(get_db)
):
    """
    Create a new todo item.
    
    Args:
        todo (TodoCreate): The todo item to create
        db (Session): Database session dependency
        
    Returns:
        Todo: The created todo item with generated fields
        
    Raises:
        HTTPException: If there's an error creating the todo
    """
    try:
        db_todo = Todo(**todo.dict())
        db.add(db_todo)
        db.commit()
        db.refresh(db_todo)
        return db_todo
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating todo: {str(e)}"
        )


@router.get(
    "", 
    response_model=List[TodoResponse],
    summary="Get all todo items",
    response_description="A list of all todo items"
)
async def read_items(
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(100, le=100, description="Maximum number of items to return"),
    db: Session = Depends(get_db)
):
    """
    Retrieve a paginated list of todo items.
    
    Args:
        skip (int): Number of items to skip (for pagination)
        limit (int): Maximum number of items to return (max 100)
        db (Session): Database session dependency
        
    Returns:
        List[Todo]: A list of todo items
    """
    return db.query(Todo).offset(skip).limit(limit).all()


@router.get(
    "/{item_id}", 
    response_model=TodoResponse,
    summary="Get a todo item by ID",
    responses={
        200: {"description": "The requested todo item"},
        404: {"description": "Todo item not found"}
    }
)
async def read_item(
    item_id: int,
    db: Session = Depends(get_db)
):
    """
    Retrieve a specific todo item by ID.
    
    Args:
        item_id (int): The ID of the todo item to retrieve
        db (Session): Database session dependency
        
    Returns:
        Todo: The requested todo item
        
    Raises:
        HTTPException: If the todo item is not found
    """
    db_todo = db.query(Todo).filter(Todo.id == item_id).first()
    if db_todo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID {item_id} not found"
        )
    return db_todo


@router.put(
    "/{item_id}", 
    response_model=TodoResponse,
    summary="Update a todo item by ID",
    responses={
        200: {"description": "The updated todo item"},
        404: {"description": "Todo item not found"}
    }
)
async def update_item(
    item_id: int,
    todo: TodoCreate,
    db: Session = Depends(get_db)
):
    """
    Update an existing todo item.
    
    Args:
        item_id (int): The ID of the todo item to update
        todo (TodoCreate): The updated todo data
        db (Session): Database session dependency
        
    Returns:
        Todo: The updated todo item
        
    Raises:
        HTTPException: If the todo item is not found or update fails
    """
    db_todo = db.query(Todo).filter(Todo.id == item_id).first()
    if not db_todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID {item_id} not found"
        )
    
    try:
        update_data = todo.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_todo, key, value)
        
        db.commit()
        db.refresh(db_todo)
        return db_todo
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating todo: {str(e)}"
        )


@router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a todo item by ID",
    responses={
        204: {"description": "Todo item successfully deleted"},
        404: {"description": "Todo item not found"}
    }
)
async def delete_item(
    item_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete a todo item by ID.
    
    Args:
        item_id (int): The ID of the todo item to delete
        db (Session): Database session dependency
        
    Raises:
        HTTPException: If the todo item is not found or deletion fails
    """
    db_todo = db.query(Todo).filter(Todo.id == item_id).first()
    if not db_todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID {item_id} not found"
        )
    
    try:
        db.delete(db_todo)
        db.commit()
        return None
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting todo: {str(e)}"
        )
