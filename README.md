# Social Network Backend (Django + DRF + PostgreSQL)

A minimal social network backend for Windows setup. Features user signup/login (JWT), profile management, posts with like/dislike toggle, and strict CORS to `http://localhost:3000`.

## Requirements
- Python 3.10+
- PostgreSQL running locally

## Windows Setup
```bat
python -m venv venv
venv\Scripts\activate
cd backend
pip install -r requirements.txt
```

Configure DB credentials in `backend/social_network/settings.py`:
```py
DATABASES = {
  'default': {
    'ENGINE': 'django.db.backends.postgresql',
    'NAME': 'social_network_db',
    'USER': 'postgres',
    'PASSWORD': 'yourpassword',
    'HOST': 'localhost',
    'PORT': '5432',
  }
}
```

Run migrations and server (from the `backend` directory):
```bat
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

## Apps
- `users/`: custom user model (email login), signup, profile
- `posts/`: create/list posts, like/dislike toggle

## Endpoints
- `POST /api/signup` – Register user
- `POST /api/login` – Obtain JWT access/refresh (email + password)
- `GET /api/profile` – Get profile (auth)
- `PATCH /api/profile` – Update profile (auth; email read-only)
- `POST /api/posts` – Create post (auth; multipart for image)
- `GET /api/posts` – List current user's posts (auth)
- `PATCH /api/posts/<id>/like` – Toggle like/dislike with body `{ "action": "like" | "dislike" }` (auth)

## Example Requests/Responses

### Signup
Request (multipart or JSON if no image):
```http
POST /api/signup
Content-Type: application/json

{
  "full_name": "Jane Doe",
  "email": "jane@example.com",
  "password": "secret123",
  "date_of_birth": "1995-05-05"
}
```
Response 201:
```json
{
  "message": "User registered successfully",
  "user": {
    "full_name": "Jane Doe",
    "email": "jane@example.com",
    "date_of_birth": "1995-05-05",
    "profile_pic": null
  }
}
```

### Login (JWT)
```http
POST /api/login
Content-Type: application/json

{ "email": "jane@example.com", "password": "secret123" }
```
Response 200:
```json
{ "refresh": "...", "access": "..." }
```

### Get Profile
```http
GET /api/profile
Authorization: Bearer <access>
```
Response 200:
```json
{
  "full_name": "Jane Doe",
  "email": "jane@example.com",
  "date_of_birth": "1995-05-05",
  "profile_pic": null
}
```

### Update Profile
```http
PATCH /api/profile
Authorization: Bearer <access>
Content-Type: application/json

{ "full_name": "Jane D." }
```
Response 200:
```json
{
  "full_name": "Jane D.",
  "email": "jane@example.com",
  "date_of_birth": "1995-05-05",
  "profile_pic": null
}
```

### Create Post
```http
POST /api/posts
Authorization: Bearer <access>
Content-Type: multipart/form-data

image=<file>&description=Hello
```
Response 201:
```json
{
  "id": 1,
  "user": 1,
  "image": "/media/posts/....jpg",
  "description": "Hello",
  "likes": 0,
  "dislikes": 0,
  "created_at": "2025-11-03T00:00:00Z"
}
```

### List My Posts
```http
GET /api/posts
Authorization: Bearer <access>
```
Response 200:
```json
[
  { "id": 1, "user": 1, "image": "/media/posts/....jpg", "description": "Hello", "likes": 0, "dislikes": 0, "created_at": "..." }
]
```

### Like/Dislike Toggle
```http
PATCH /api/posts/1/like
Authorization: Bearer <access>
Content-Type: application/json

{ "action": "like" }
```
Response 200:
```json
{ "message": "Added like", "likes": 1, "dislikes": 0 }
```

## JWT Flow
- `POST /api/login` returns `access` and `refresh` tokens.
- Use `Authorization: Bearer <access>` for protected endpoints.
- Refresh access token via `POST /api/token/refresh` with `{ "refresh": "..." }`.

## Notes
- CORS is restricted to `http://localhost:3000` via custom middleware `social_network/middleware.py`.
- Media served in development under `/media/`.
- Passwords are hashed using `make_password()` during signup.
