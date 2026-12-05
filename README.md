# Movie Rating API

A small REST API built with Django REST Framework for browsing movies and letting authenticated users rate them.

## Features

- Register users and obtain an authentication token by logging in.
- List and view movie records without signing in.
- Allow staff users to add movies.
- Allow authenticated users to maintain one rating per movie.
- Validate ratings on a 0–10 scale.

Movie detail is read-only. There are no movie update or delete endpoints. An authenticated user can submit a rating from 0 to 10, then change their own rating by submitting again. Movie responses expose `average_rating`, calculated from user ratings; it is `null` until someone rates the movie. The average is rounded to one decimal place.

## Technology

- Python
- Django 5.2.20
- Django REST Framework 3.18.3
- SQLite

## Setup

```sh
git clone https://github.com/MSRhmn/movie-rating-app.git
cd movie-rating-app
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # Windows: copy .env.example .env
# Generate a key and put it after DJANGO_SECRET_KEY= in .env:
python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Keep `.env` local; it is ignored by Git. The `.env.example` file documents the required setting without including a key.

The superuser can add movies. Use its credentials to obtain a token below. The Django admin is available at `http://localhost:8000/admin/`.

## API examples

The API base URL is `http://localhost:8000/api/v1/`.

### Register

```sh
curl -X POST http://localhost:8000/api/v1/register/ \
  -H 'Content-Type: application/json' \
  -d '{"username":"newuser","password":"newpassword","email":"newuser@example.com"}'
```

### Log in

Registration does not return a token. Log in to receive one:

```sh
curl -X POST http://localhost:8000/api/v1/login/ \
  -H 'Content-Type: application/json' \
  -d '{"username":"admin","password":"your-password"}'
```

Use the returned `token` value in the `Authorization` header for protected requests.

### List movies

```sh
curl http://localhost:8000/api/v1/movies/
```

### Get a movie

```sh
curl http://localhost:8000/api/v1/movies/1/
```

### Add a movie (staff only)

```sh
curl -X POST http://localhost:8000/api/v1/movies/ \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Token YOUR_AUTH_TOKEN' \
  -d '{"title":"Example Movie","genre":"Drama","release_date":"2024-01-01"}'
```

### Submit or update your rating

The first submission returns `201 Created`. Submitting again for the same movie updates your existing rating and returns `200 OK`.

```sh
curl -X POST http://localhost:8000/api/v1/movies/1/rate/ \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Token YOUR_AUTH_TOKEN' \
  -d '{"rating":"8.5"}'
```
