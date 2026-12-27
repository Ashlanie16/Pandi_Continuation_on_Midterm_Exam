from fastapi import APIRouter, HTTPException, Request
from sqlmodel import Session, SQLModel, select

from database import engine
from models import Like, Post, User
from routers.users import get_user

router = APIRouter(prefix="/posts", tags=["posts"])

class NewPost(SQLModel):
    text: str
    anonymous: bool = False

@router.get("/")
async def get_posts(request: Request):
    with Session(engine) as session:
        user = get_user(session, request)
        posts = []
        statement = select(Post, User).join(User)
        for post, author in session.exec(statement):
            mine = post.user_id == user.id
            # a private account's posts are for its owner only
            if author.private and not mine:
                continue
            name = author.username
            if post.anonymous:
                name = "Anonymous"
            posts.append({"id": post.id, "author": name, "text": post.text,
                          "likes": post.likes, "mine": mine})
        return {"posts": posts}

@router.post("/", status_code=201)
async def create_post(request: Request, new: NewPost):
    with Session(engine) as session:
        user = get_user(session, request)
        if len(new.text) < 1 or len(new.text) > 280:
            raise HTTPException(400, "Write 1 to 280 characters")
        # so that typed text is not read as HTML
        text = new.text.replace("<", "&lt;")
        session.add(Post(user_id=user.id, text=text, anonymous=new.anonymous))
        session.commit()
    return {"message": "Posted"}

@router.post("/{id}/like")
async def like_post(request: Request, id: int):
    with Session(engine) as session:
        user = get_user(session, request)
        post = session.get(Post, id)
        if not post:
            raise HTTPException(404, "Post not found")
        author = session.get(User, post.user_id)
        if author.private and post.user_id != user.id:
            raise HTTPException(404, "Post not found")
        statement = select(Like).where(Like.post_id == id).where(Like.user_id == user.id)
        like = session.exec(statement).first()
        if like:
            session.delete(like)
            post.likes = post.likes - 1
        else:
            session.add(Like(post_id=id, user_id=user.id))
            post.likes = post.likes + 1
        session.add(post)
        session.commit()
    return {"message": "Done"}

@router.delete("/{id}")
async def delete_post(request: Request, id: int):
    with Session(engine) as session:
        user = get_user(session, request)
        post = session.get(Post, id)
        if not post:
            raise HTTPException(404, "Post not found")
        # Authorization: only the owner can delete
        if post.user_id != user.id:
            raise HTTPException(403, "You can only delete your own posts")
        for like in session.exec(select(Like).where(Like.post_id == id)).all():
            session.delete(like)
        session.delete(post)
        session.commit()
    return {"message": "Deleted"}
