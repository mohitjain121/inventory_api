# 📦 Inventory Management API

A RESTful API built with **FastAPI** and **SQLAlchemy** to manage product inventory, featuring secure user authentication, password hashing, and resource isolation. This microservice supports full CRUD operations, dynamic search, pagination, and sorting.

## 🚀 Features

- **CRUD Operations**: Create, Read, Update, and Delete products.
- **Search**: Filter products by name via query parameters.
- **JWT Authentication:** Secure login system using **JSON Web Tokens (OAuth2)**.
- **Password Security:** Industry-standard **Bcrypt** hashing (passwords are never stored as plain text).
- **Resource Isolation:** Users can only Create, Read, and Delete *their own* items.
- **Swagger UI Integration:** Built-in interactive documentation with a "Lock/Authorize" button.
- **Pagination**: Efficiently limit and skip results for large datasets.
- **Sorting**: Sort by Price, Name, or Quantity (Ascending/Descending).
- **Data Persistence**: SQLite database integration using SQLAlchemy ORM.
- **Validation**: Strict data validation using Pydantic models.
- **Docker**: Docker file added to build the image.
- **CORS Enabled:** Configured to allow cross-origin requests, making it ready for Frontend integration (React/Vue/Mobile).

## 🛠️ Tech Stack

- **Framework**: FastAPI (Python)
- **Database**: SQLite (via SQLAlchemy)
- **Server**: Uvicorn
- **Passlib[bcrypt]** (Password Hashing)
- **Python-Jose** (JWT Token generation)

## ⚙️ Installation & Setup

1. **Clone the repository**
   ```bash
   git clone [inventory](https://github.com/mohitjain121/inventory-api.git)
   cd inventory-api
   ```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Run the server**
```bash
uvicorn app.main:app --reload
```

4. **Access the API Open your browser and go to the interactive documentation:** 
    http://127.0.0.1:8000/docs

5. **Products**

| Method | Endpoint    | Description                                           | Auth Required  |
|--------|-------------|-------------------------------------------------------|----------------|
| POST   | /login      | Login to receive Access Token                         | ❌ No          |
| POST   | /users      | Create a new user account                             | ❌ No          |
| GET    | /inventory  | Get all items (supports search, limit, skip, sort by) | ❌ No          |
| POST   | /items      | Create a new item                                     | ✅ Yes (Token) |
| GET    | /items/{id} | Get a specific item by ID                             | ❌ No          |
| DELETE | /items/{id} | Delete an item (Must be Owner)                        | ✅ Yes (Token) |
| PUT    | /items/{id} | Update an item (Must be Owner)                        | ✅ Yes (Token) |



**Further Developments and Scalability Strategy:**

1.  **Modularization**: This project currently uses a **monolithic architecture** in `main.py` for simplicity. Currently, all your API routes (Create, Read, Update, Delete) live inside `main.py`. A scalable fix is the "API Router" breakdown. Split `main.py` into `routers/products.py`, `routers/users.py`, others as per the contextual usecases. `main.py` becomes a controller that imports them.
2.  **Database**: Migrate from SQLite to a scalable database (ex. Postgres) for high-concurrency write operations. It will require a single line URL change in your `env` file.
3.  **Synchronous Architecture**: Currently, the database codes are Synchronous. To scale, you would switch to an asynchronous driver (like asyncpg for Postgres), use SQLAlchemy's AsyncSession, and rewrite database calls with await.
4. 

## ⚖️ Personal Context

I have prior experience working with API integrations and am now expanding my technical expertise into the underlying infrastructure that powers them. This project serves as a deep dive into API architecture and backend systems. Please feel free to critique the code regarding performance, scalability, or any logical lapses.
