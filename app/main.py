import logging
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security.oauth2 import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from .database import engine, get_db
from . import models, schemas
from .schemas import UserCreate
from .models import User
from .hashing import hash_password, verify_password
from . import oauth2
from fastapi.middleware.cors import CORSMiddleware

# --- 1. CONFIGURE LOGGING ---
# This sets up the logger to write to a file AND the console
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("app.log"), 
        logging.StreamHandler()         
    ]
)
logger = logging.getLogger(__name__)

# Create Database Tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# Define who is allowed to talk to the API
# specific_origins = ["http://localhost:3000", "https://alibaba.com"]
# For development, we often use ["*"] to allow EVERYONE (Public API)
origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"], # Allows GET, POST, PUT, DELETE, etc.
    allow_headers=["*"], # Allows all headers (like Authorization)
)

@app.post("/items", status_code=status.HTTP_201_CREATED, response_model=schemas.ProductResponse)
def create_product(product: schemas.ProductCreate, db: Session = Depends(get_db), current_user_id: int = Depends(oauth2.get_current_user)):
    new_item = models.InventoryItem(
        owner_id = current_user_id,
        name = product.name,
        price = product.price,
        quantity = product.quantity
    )
    
    try:
        db.add(new_item)    
        db.commit()
        db.refresh(new_item)
        logger.info(f"Item created: {new_item.name} (ID: {new_item.id}) by User {current_user_id}")
        return new_item
    except Exception as e:
        logger.error(f"Failed to create item: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")

@app.get("/items", response_model=list[schemas.ProductResponse])
def read_all_products(search : str | None = None, skip: int = 0, limit: int = 10, sort_by: str = "id", sort_order: str = "asc", db: Session = Depends(get_db)):
    
    query = db.query(models.InventoryItem)
    
    if search:
        query = query.filter(models.InventoryItem.name.contains(search))
        logger.info(f"Search query received: '{search}'")

    allowed_sort_fields = ["id", "name", "price", "quantity"]
    if sort_by not in allowed_sort_fields:
        sort_by = "id"

    sort_column = getattr(models.InventoryItem, sort_by)

    if sort_order == "desc":
        query = query.order_by(sort_column.desc())
    else: 
        query = query.order_by(sort_column)

    items = query.offset(skip).limit(limit).all()
    return items

@app.get("/items/{item_id}", response_model=schemas.ProductResponse)
def read_one_product(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.InventoryItem).filter(models.InventoryItem.id == item_id).first()

    if not item:
        logger.warning(f"404 Not Found: Item ID {item_id}")
        raise HTTPException(status_code=404, detail="Product not found")
    
    return item

@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(item_id: int, db: Session = Depends(get_db), current_user_id: int = Depends(oauth2.get_current_user)):
    item = db.query(models.InventoryItem).filter(models.InventoryItem.id == item_id).first()
    
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    
    if item.owner_id != current_user_id:
        logger.warning(f"SECURITY ALERT: User {current_user_id} tried to delete Item {item_id} owned by User {item.owner_id}")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to perform requested action")

    db.delete(item)
    db.commit()
    logger.info(f"Item {item_id} deleted by User {current_user_id}")
    return None


@app.put("/items/{item_id}", response_model=schemas.ProductResponse)
def update_product(item_id: int, product: schemas.ProductCreate, db: Session = Depends(get_db), current_user_id: int = Depends(oauth2.get_current_user)):
    item = db.query(models.InventoryItem).filter(models.InventoryItem.id == item_id).first()

    if not item:
        raise HTTPException(status_code=404, detail="Product not found")
    
    if item.owner_id != current_user_id:
        logger.warning(f"SECURITY ALERT: User {current_user_id} tried to update Item {item_id} owned by User {item.owner_id}")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to perform requested action")
    
    update_data = product.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(item, key, value)

    db.commit()
    db.refresh(item)
    logger.info(f"Item {item_id} updated by User {current_user_id}")
    return item

# User Creation Endpoint

@app.post("/users/", response_model=schemas.UserOut)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    
    existing_user = db.query(models.User).filter(models.User.email == user.email).first()
    if existing_user:
        logger.warning(f"Registration failed: Email {user.email} already exists")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    
    logger.debug(f"Creating user with email: {user.email}")
    
    db_user = models.User(email = user.email, password = hash_password(user.password))

    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    logger.info(f"New user registered: {user.email} (ID: {db_user.id})")
    return db_user

# Login Endpoint

@app.post("/login", response_model=schemas.Token)
def login_user(user_credentials: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):

    existing_user = db.query(models.User).filter(models.User.email == user_credentials.username).first()
    
    if not existing_user or not verify_password(user_credentials.password, existing_user.password):
        logger.warning(f"Failed login attempt for: {user_credentials.username}")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Credentials")
    
    access_token = oauth2.create_access_token(data={"user_id": existing_user.id})
    
    logger.info(f"User logged in successfully: {user_credentials.username}")
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/inventory", response_model=list[schemas.ProductResponse])
def get_inventory(db: Session = Depends(get_db), current_user_id: int = Depends(oauth2.get_current_user)):

    inventory = db.query(models.InventoryItem).filter(models.InventoryItem.owner_id == current_user_id).all()

    logger.debug(f"Retrieved {len(inventory)} items for User {current_user_id}")

    return inventory