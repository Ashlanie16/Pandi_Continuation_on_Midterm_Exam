# Sanctuary

A lightweight social media app that protects privacy. The midterm brief asked for a frontend-only social app. This final version adds a FastAPI backend with authentication and authorization.

## Features

- Sign up, log in and log out
- Feed: read, write, like and delete posts
- Anonymous posting
- Profile with a bio and your own posts
- Private account: only you can see your posts
- Delete all your posts, or your whole account

## Pages

| File | Page | Login needed |
|---|---|---|
| `index.html` | Home | No |
| `pages/signup.html` | Sign up | No |
| `pages/login.html` | Log in | No |
| `pages/feed.html` | Main feed | Yes |
| `pages/profile.html` | User profile | Yes |
| `pages/settings.html` | Privacy settings | Yes |
| `pages/about.html` | About us | No |
| `pages/privacy.html` | Privacy notes | No |

## Folder structure

    README.md
    index.html          home page
    pages/              the other pages
    src/css/style.css   design
    src/js/main.js      frontend logic (calls the API with Axios)
    assets/img/         logo
    app.py              starts FastAPI, sets CORS, adds the routers
    database.py         database connection
    database.db         SQLite database (created when you run the app)
    models.py           database tables
    routers/users.py    accounts, login, profile, privacy
    routers/posts.py    posts and likes
    requirements.txt      Python packages
    .vscode/            stops Live Server reloading on database changes

## How to run

You need Python 3.10 or newer, VS Code with the Live Server extension, and internet (Axios loads from a CDN).

1. In VS Code, use File > Open Folder and pick this repository's folder.
2. In the terminal:

       pip install -r requirements.txt
       uvicorn app:app --reload

3. Right-click `index.html` and choose Open with Live Server.

The API must run on port 8000 and Live Server on port 5500. Interactive API docs: http://127.0.0.1:8000/docs

## API

| Method | Path | What it does | Login needed |
|---|---|---|---|
| GET | `/` | Check that the API runs | No |
| POST | `/signup` | Create an account | No |
| POST | `/login` | Get a token | No |
| GET | `/me` | Your profile | Yes |
| PUT | `/me/bio` | Save your bio | Yes |
| PUT | `/me/privacy` | Make your account private or public | Yes |
| DELETE | `/me/posts` | Delete all your posts | Yes |
| DELETE | `/me` | Delete your account | Yes |
| GET | `/posts/` | Read the feed | Yes |
| POST | `/posts/` | Write a post | Yes |
| POST | `/posts/{id}/like` | Like or unlike | Yes |
| DELETE | `/posts/{id}` | Delete your post | Yes |

Status codes: 200 OK, 201 created, 400 bad input, 401 not logged in, 403 not allowed, 404 not found, 422 wrong data format.

## Authentication (who are you?)

1. Sign up saves the password as a SHA-256 hash, not as plain text.
2. Log in compares the hashes and returns a JWT that expires in 1 hour.
3. The browser keeps the JWT in `localStorage` and sends it as `Authorization: Bearer <token>`.
4. The server checks the signature and expiry on every protected request.

## Authorization (what may you do?)

- Only the owner can delete a post (otherwise 403).
- A private account's posts are hidden from others, and cannot be liked by them.
- Profile and settings routes only change the logged-in user's own data.

## Database

| Table | Columns |
|---|---|
| User | id, username, password (hash), bio, private |
| Post | id, user_id, text, anonymous, likes |
| Like | id, post_id, user_id |

## Privacy and security

- Only a username and password are collected.
- Anonymous posts hide the author's name from other users. The database still records the author.
- CORS allows only the Live Server addresses.
- Signup and login are limited to 2 tries per second.
- `<` in posts is replaced so that typed text is not run as HTML.

## Limitations

- This is a school prototype, without HTTPS.
- SHA-256 without a salt is weak for real passwords. Do not reuse a real password.
- Logging out removes the token from the browser; a copied token stays valid until it expires.
- Restarting the server logs everyone out, unless the `SECRET_KEY` environment variable is set.

## Credits

Built with help from AI (Claude).
