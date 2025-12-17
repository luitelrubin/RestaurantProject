# Restaurant API 🍽️

A fully-featured RESTful API built with Django REST Framework for managing a restaurant's menu, cart, orders, and delivery system with role-based access control.

## 📋 Table of Contents

- [Features](#features)
- [Technologies](#technologies)
- [Installation](#installation)
- [Configuration](#configuration)
- [API Endpoints](#api-endpoints)
- [Authentication](#authentication)
- [User Roles](#user-roles)
- [API Documentation](#api-documentation)
- [Database Schema](#database-schema)

## ✨ Features

- **Menu Management**: Browse and manage menu items with categories
- **Shopping Cart**: Add/remove items to cart with automatic price calculation
- **Order System**: Create and track orders with status updates
- **Role-Based Access Control**: Different permissions for Customers, Managers, and Delivery Crew
- **JWT Authentication**: Secure token-based authentication
- **PostgreSQL Database**: Robust data persistence
- **API Documentation**: Interactive Swagger/OpenAPI documentation
- **Filtering & Search**: Search menu items and filter by category
- **Order Tracking**: Track order status and delivery assignments

## 🛠️ Technologies

- **Backend**: Django 6.0
- **API**: Django REST Framework 3.16.1
- **Authentication**: JWT (djangorestframework-simplejwt 5.5.1)
- **Database**: PostgreSQL (psycopg 3.3.2)
- **API Documentation**: drf-spectacular 0.29.0
- **User Management**: Djoser 2.3.3
- **Environment Variables**: python-decouple 3.8

## 🚀 Installation

### Prerequisites

- Python 3.10+
- PostgreSQL 12+
- pip

### Setup

1. **Clone the repository**

```bash
git clone https://github.com/luitelrubin/RestaurantProject.git
cd Restaurant
```

2. **Create and activate virtual environment**

```bash
python -m venv .venv
# On Windows
.venv\Scripts\activate
# On macOS/Linux
source .venv/bin/activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Set up environment variables**

Create a `.env` file in the root directory:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True

DB_NAME=restaurant_db
DB_USER=your_db_user
DB_PASSWORD=your_db_password
DB_HOST=localhost
DB_PORT=5432
```

5. **Run migrations**

```bash
python manage.py migrate
```

6. **Create required groups**

```bash
python manage.py shell
```

```python
from django.contrib.auth.models import Group
Group.objects.get_or_create(name='Manager')
Group.objects.get_or_create(name='Delivery crew')
exit()
```

7. **Create superuser**

```bash
python manage.py createsuperuser
```

8. **Run the development server**

```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000/`

## ⚙️ Configuration

### JWT Settings

JWT tokens are configured in `settings.py`:

- **Access Token Lifetime**: 1 day
- **Refresh Token Lifetime**: 7 days
- **Auth Header Type**: JWT

### Time Zone

The project is configured for Asia/Kathmandu timezone. Modify in `settings.py` if needed.

## 📡 API Endpoints

### Authentication

| Method | Endpoint             | Description       |
| ------ | -------------------- | ----------------- |
| POST   | `/auth/users/`       | User registration |
| POST   | `/auth/jwt/create/`  | Obtain JWT token  |
| POST   | `/auth/jwt/refresh/` | Refresh JWT token |

### Categories

| Method | Endpoint          | Description         | Permission    |
| ------ | ----------------- | ------------------- | ------------- |
| GET    | `/api/categories` | List all categories | All           |
| POST   | `/api/categories` | Create category     | Manager/Admin |

### Menu Items

| Method    | Endpoint               | Description          | Permission    |
| --------- | ---------------------- | -------------------- | ------------- |
| GET       | `/api/menu-items`      | List all menu items  | All           |
| POST      | `/api/menu-items`      | Create menu item     | Manager/Admin |
| GET       | `/api/menu-items/{id}` | Get single menu item | All           |
| PUT/PATCH | `/api/menu-items/{id}` | Update menu item     | Manager/Admin |
| DELETE    | `/api/menu-items/{id}` | Delete menu item     | Manager/Admin |

### Cart

| Method | Endpoint               | Description              | Permission    |
| ------ | ---------------------- | ------------------------ | ------------- |
| GET    | `/api/cart/menu-items` | View current user's cart | Authenticated |
| POST   | `/api/cart/menu-items` | Add item to cart         | Authenticated |
| DELETE | `/api/cart/menu-items` | Clear cart               | Authenticated |

### Orders

| Method    | Endpoint           | Description            | Permission                  |
| --------- | ------------------ | ---------------------- | --------------------------- |
| GET       | `/api/orders`      | List orders            | Authenticated               |
| POST      | `/api/orders`      | Create order from cart | Customer                    |
| GET       | `/api/orders/{id}` | Get order details      | Owner/Manager/Assigned Crew |
| PUT/PATCH | `/api/orders/{id}` | Update order           | Manager/Assigned Crew       |
| DELETE    | `/api/orders/{id}` | Delete order           | Manager/Admin               |

### User Group Management

| Method | Endpoint                          | Description               | Permission    |
| ------ | --------------------------------- | ------------------------- | ------------- |
| GET    | `/api/groups/manager/users`       | List managers             | Admin         |
| POST   | `/api/groups/manager/users`       | Add user to managers      | Admin         |
| DELETE | `/api/groups/manager/users`       | Remove user from managers | Admin         |
| GET    | `/api/groups/delivery-crew/users` | List delivery crew        | Admin/Manager |
| POST   | `/api/groups/delivery-crew/users` | Add user to delivery crew | Admin/Manager |
| DELETE | `/api/groups/delivery-crew/users` | Remove from delivery crew | Admin/Manager |

## 🔐 Authentication

### Obtaining JWT Token

**Request:**

```bash
POST /auth/jwt/create/
Content-Type: application/json

{
    "username": "your_username",
    "password": "your_password"
}
```

**Response:**

```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### Using JWT Token

Include the token in the Authorization header:

```
Authorization: JWT <your_access_token>
```

## 👥 User Roles

### Customer (Default User)

- Browse menu items and categories
- Add items to cart
- Create orders from cart items
- View own orders

### Manager

- All customer permissions
- Create/update/delete menu items and categories
- View all orders
- Assign delivery crew to orders
- Update order details
- Manage delivery crew members

### Delivery Crew

- View assigned orders
- Update delivery status of assigned orders

### Admin

- Full access to all features
- Manage user groups
- Access Django admin panel

## 📚 API Documentation

Interactive API documentation is available at:

- **Swagger UI**: `http://localhost:8000/api/schema/swagger-ui/`
- **OpenAPI Schema**: `http://localhost:8000/api/schema/`

To regenerate the schema:

```bash
python manage.py spectacular --color --file schema.yml
```

## 🗄️ Database Schema

### Models

#### Category

- `id`: Primary Key
- `slug`: Slug field
- `title`: Category name

#### MenuItem

- `id`: Primary Key
- `title`: Item name
- `price`: Item price
- `featured`: Boolean flag
- `category`: Foreign Key to Category

#### Cart

- `id`: Primary Key
- `user`: Foreign Key to User
- `menuitem`: Foreign Key to MenuItem
- `quantity`: Item quantity
- `unit_price`: Price per unit (auto-populated from MenuItem)
- `price`: Total price (quantity × unit_price)

#### Order

- `id`: Primary Key
- `user`: Foreign Key to User (customer)
- `delivery_crew`: Foreign Key to User (delivery person)
- `status`: Boolean (0=pending, 1=delivered)
- `total`: Total order amount
- `date`: Order creation date

#### OrderItem

- `id`: Primary Key
- `order`: Foreign Key to Order
- `menuitem`: Foreign Key to MenuItem
- `quantity`: Item quantity
- `price`: Total price for this item

## 🔧 Development

### Running Tests

```bash
python manage.py test
```

### Making Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### Accessing Admin Panel

Navigate to `http://localhost:8000/admin/` and login with superuser credentials.

## 📝 License

This project is licensed under the MIT License.

## 👨‍💻 Author

Rubin

## 🤝 Contributing

Contributions, issues, and feature requests are welcome!
