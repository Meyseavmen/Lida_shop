# Check Lida Shop Shop - Setup Guide

## Project Overview
**Check Lida Shop Shop** is a cosmetic e-commerce website built with Django, featuring elegant design for beauty products.

## Features Implemented
✅ User authentication (Register, Login, Logout)
✅ Product catalog with categories (Skincare, Makeup, Perfume, Hair Care)
✅ Product search and filtering
✅ Shopping cart with quantity management
✅ Product detail pages
✅ Contact form
✅ About page
✅ Admin panel for product management
✅ Responsive design with elegant pink/nude/gold theme

## Quick Start

### 1. Database Setup (Already Done)
The database has been migrated and sample products have been loaded.

### 2. Create Admin User
To access the admin panel at `http://localhost:8000/admin/`, create a superuser:
```powershell
python manage.py createsuperuser
```
Follow the prompts to set username, email, and password.

### 3. Run Development Server
```powershell
python manage.py runserver
```

Visit: `http://localhost:8000/`

## Sample Products
The database includes 4 sample cosmetic products:
- Velvet Rose Lipstick ($19.99) - Makeup
- Glow Serum ($29.50) - Skincare
- Midnight Oud Perfume ($59.00) - Perfume
- Silk Repair Shampoo ($15.99) - Hair Care

## Admin Panel
Access at: `http://localhost:8000/admin/`
- Add, edit, or delete products
- Upload product images
- Manage user carts

## Available Pages
- **Home**: `/` - Hero section with featured products
- **Shop**: `/shop/` - Browse all products with search and category filters
- **Product Detail**: `/product/<id>/` - View product details and add to cart
- **Cart**: `/cart/` - View and manage cart items (requires login)
- **About**: `/about/` - About Check Lida Shop Shop
- **Contact**: `/contact/` - Contact form
- **Register**: `/register/` - Create new account
- **Login**: `/login/` - User login

## Design Theme
- **Colors**: Pink (#f7d6e0), Nude (#f7efe9), Gold (#c59d5f)
- **Fonts**: Playfair Display (headings), Inter (body text)
- **Style**: Elegant, feminine, modern beauty aesthetic

## Project Structure
```
MadamDashop/
├── madamdashop/         # Django project settings
├── shop/                # Main app (models, views, forms)
├── templates/           # HTML templates
├── static/              # CSS and static files
├── media/               # Uploaded product images
├── db.sqlite3           # Database
└── requirements.txt     # Python dependencies
```

## Adding Products
1. Login to admin panel
2. Click "Products" → "Add Product"
3. Fill in name, price, description, category
4. Upload product image (optional)
5. Save

## Tech Stack
- **Backend**: Django 5.x
- **Database**: SQLite
- **Frontend**: HTML, CSS, Django Templates
- **Authentication**: Django Auth System
- **Image Handling**: Pillow

## Next Steps
- Create a superuser account
- Add more products via admin panel
- Upload product images
- Test user registration and shopping cart
- Customize the design as needed

---
**Check Lida Shop Shop** - Enhance Your Natural Beauty 💄✨
