import hashlib
import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import APIRouter, HTTPException, Request
from sqlmodel import Session, SQLModel, select

from database import engine
from models import Like, Post, User

router = APIRouter(tags=["users"])
# signs the login tokens; never written in the code
SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)

class Account(SQLModel):
    username: str
    password: str

class Bio(SQLModel):
    bio: str

class Privacy(SQLModel):
    private: bool

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# a JWT holds the username and expires after 1 hour
def create_token(username):
    expires = datetime.now(timezone.utc) + timedelta(hours=1)
    return jwt.encode({"sub": username, "exp": expires}, SECRET_KEY, algorithm="HS256")

# Authentication: who is making the request?
def get_user(session, request):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    try:
        data = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Please log in")
    statement = select(User).where(User.username == data["sub"])
    user = session.exec(statement).first()
    if not user:
        raise HTTPException(401, "Please log in")
    return user

@router.post("/signup", status_code=201)
async def signup(account: Account):
    username = account.username.lower()
    if not username.isalnum() or len(username) < 3 or len(username) > 30:
        raise HTTPException(400, "Username must be 3 to 30 letters or numbers")
    if len(account.password) < 8:
        raise HTTPException(400, "Password must be 8 or more characters")
    with Session(engine) as session:
        statement = select(User).where(User.username == username)
        if session.exec(statement).first():
            raise HTTPException(400, "Username is already taken")
        session.add(User(username=username, password=hash_password(account.password)))
        session.commit()
    return {"message": "Account created. You can log in now."}

@router.post("/login")
async def login(account: Account):
    with Session(engine) as session:
        statement = select(User).where(User.username == account.username.lower())
        user = session.exec(statement).first()
        if not user or user.password != hash_password(account.password):
            raise HTTPException(401, "Wrong username or password")
    return {"message": "Logged in", "token": create_token(user.username)}

@router.get("/me")
async def get_me(request: Request):
    with Session(engine) as session:
        user = get_user(session, request)
        return {"username": user.username, "bio": user.bio, "private": user.private}

@router.put("/me/bio")
async def save_bio(request: Request, data: Bio):
    with Session(engine) as session:
        user = get_user(session, request)
        if len(data.bio) > 160:
            raise HTTPException(400, "Bio is too long")
        user.bio = data.bio
        session.add(user)
        session.commit()
    return {"message": "Bio saved"}

@router.put("/me/privacy")
async def save_privacy(request: Request, data: Privacy):
    with Session(engine) as session:
        user = get_user(session, request)
        user.private = data.private
        session.add(user)
        session.commit()
    return {"message": "Setting saved"}

def remove_posts(session, user_id):
    for post in session.exec(select(Post).where(Post.user_id == user_id)).all():
        for like in session.exec(select(Like).where(Like.post_id == post.id)).all():
            session.delete(like)
        session.delete(post)

@router.delete("/me/posts")
async def delete_my_posts(request: Request):
    with Session(engine) as session:
        user = get_user(session, request)
        remove_posts(session, user.id)
        session.commit()
    return {"message": "Your posts were deleted"}

@router.delete("/me")
async def delete_account(request: Request):
    with Session(engine) as session:
        user = get_user(session, request)
        remove_posts(session, user.id)
        # take back the likes this user gave
        for like in session.exec(select(Like).where(Like.user_id == user.id)).all():
            post = session.get(Post, like.post_id)
            if post:
                post.likes = post.likes - 1
                session.add(post)
            session.delete(like)
        session.delete(user)
        session.commit()
    return {"message": "Account deleted"}
