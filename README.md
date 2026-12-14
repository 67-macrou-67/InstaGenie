
# InstaGenie

InstaGenie is a Python application inspired by Instagram, designed to help users organize and share product wishlists.

## Features

- Instagram-inspired user interface
- User registration and authentication
- Multiple wishlists for each user
- Create, rename and delete wishlists
- Add, edit, move and delete products
- Automatic product information extraction from URLs
- Product name, image, price and description
- Share wishlists with other users
- Mark products as planned or bought
- SQLite database for persistent storage

## Technologies

- Python
- Flet 1.0.4
- SQLite

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/67-macrou-67/InstaGenie.git
cd InstaGenie
```

### 2. Create a virtual environment

```bash
py -m venv .venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Run the application

```bash
python main.py
```

## Database

InstaGenie uses SQLite.

The database file (`instagenie.db`) is created automatically when the application initializes its database for the first time.

Each user can create a new account and manage their own wishlists.

The personal database is not included in the GitHub repository.

## Project Structure

- `main.py` – application interface and navigation
- `database.py` – database initialization and migrations
- `users.py` – registration and authentication
- `wishlist.py` – wishlist and product management
- `product_scraper.py` – product information extraction
- `requirements.txt` – Python dependencies

## Author

InstaGenie Project
