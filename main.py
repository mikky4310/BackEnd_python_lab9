"""Работа с FastAPI"""

import uvicorn
from sqlalchemy.orm import Session
from fastapi import Depends, FastAPI, Body
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse, FileResponse
from database import Base, engine, SessionLocal, User, Post, add

app = FastAPI()

app.mount("/static", StaticFiles(directory = "public"), name = "static")

Base.metadata.create_all(bind=engine)

add()

def get_db():
    """внедрение сессии бд"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def main():
    """главная страница"""
    return FileResponse("public/index.html")

@app.get("/api/users")
def get_users(db: Session = Depends(get_db)):
    """Получение пользователя"""
    users = db.query(User).all()
    return [
        {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "posts_count": len(user.posts)
        }
        for user in users
    ]

@app.get("/api/users/{id}")
def get_user(id: int, db: Session = Depends(get_db)):
    """Получения одного пользователя по id"""
    user = db.query(User).filter(User.id == id).first()
    if user is None:
        return JSONResponse(status_code=404, content={"message": "Пользователь не найден"})

    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "posts": [
            {"id": post.id, "title": post.title, "content": post.content}
            for post in user.posts
        ]
    }

@app.post("/api/users")
def create_user(data: dict = Body(), db: Session = Depends(get_db)):
    """Получаем пользователя"""
    try:
        if not all(k in data for k in ["username", "email", "password"]):
             return JSONResponse(status_code=400, content={"message": "Не все обязательные поля заполнены"})

        user = User(
            username=data["username"],
            email=data["email"],
            password=data["password"]
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "posts_count": 0
        }
    except Exception as e:
        db.rollback()
        return JSONResponse(status_code=400, content={"message": f"Ошибка при создании пользователя: {e}"})

@app.put("/api/users/{id}")
def update_user(id: int, data: dict = Body(), db: Session = Depends(get_db)):
    """Получаем пользователя и находим его"""
    user = db.query(User).filter(User.id == id).first()
    if user is None:
        return JSONResponse(status_code=404, content={"message": "Пользователь не найден"})

    try:
        if "username" in data:
            user.username = data["username"]
        if "email" in data:
            user.email = data["email"]
        if "password" in data and data["password"] != "":
            user.password = data["password"]

        db.commit()
        db.refresh(user)
        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "posts_count": len(user.posts)
        }
    except Exception as e:
        db.rollback()
        return JSONResponse(status_code=400, content={"message": f"Ошибка при обновлении пользователя: {e}"})

@app.delete("/api/users/{id}")
def delete_user(id: int, db: Session = Depends(get_db)):
    """Удаляем пользователя"""
    user = db.query(User).filter(User.id == id).first()
    if user is None:
        return JSONResponse(status_code=404, content={"message": "Пользователь не найден"})

    try:
        db.delete(user)
        db.commit()
        return {"message": f"Пользователь {user.username} и все его посты удалены"}
    except Exception as e:
        db.rollback()
        return JSONResponse(status_code=400, content={"message": f"Ошибка при удалении пользователя: {e}"})
    
@app.get("/api/posts")
def get_posts(db: Session = Depends(get_db)):
    """Получаем пост"""
    posts = db.query(Post).all()
    return [
        {
            "id": post.id,
            "title": post.title,
            "content": post.content,
            "author_id": post.user_id,
            "author_name": post.author.username if post.author else "Неизвестный автор"
        }
        for post in posts
    ]

@app.get("/api/posts/{id}")
def get_post(id: int, db: Session = Depends(get_db)):
    """Получаем пост по id"""
    post = db.query(Post).filter(Post.id == id).first()
    if post is None:
        return JSONResponse(status_code=404, content={"message": "Пост не найден"})

    return {
        "id": post.id,
        "title": post.title,
        "content": post.content,
        "author_id": post.user_id,
        "author_name": post.author.username if post.author else "Неизвестный автор"
    }

@app.post("/api/posts")
def create_post(data: dict = Body(), db: Session = Depends(get_db)):
    """Получаем посты"""
    try:
        user = db.query(User).filter(User.id == data["user_id"]).first()
        if user is None:
            return JSONResponse(status_code=404, content={"message": "Пользователь не найден"})

        post = Post(
            title=data["title"],
            content=data["content"],
            user_id=data["user_id"]
        )
        db.add(post)
        db.commit()
        db.refresh(post)
        return {
            "id": post.id,
            "title": post.title,
            "content": post.content,
            "author_id": post.user_id,
            "author_name": user.username
        }
    except Exception as e:
        db.rollback()
        return JSONResponse(status_code=400, content={"message": f"Ошибка при создании поста: {e}"})

@app.put("/api/posts/{id}")
def update_post(id: int, data: dict = Body(), db: Session = Depends(get_db)):
    """Получаем пост и ищем"""
    post = db.query(Post).filter(Post.id == id).first()
    if post is None:
        return JSONResponse(status_code=404, content={"message": "Пост не найден"})

    try:
        if "title" in data:
            post.title = data["title"]
        if "content" in data:
            post.content = data["content"]

        db.commit()
        db.refresh(post)
        return {
            "id": post.id,
            "title": post.title,
            "content": post.content,
            "author_id": post.user_id,
            "author_name": post.author.username if post.author else "Неизвестный автор"
        }
    except Exception as e:
        db.rollback()
        return JSONResponse(status_code=400, content={"message": f"Ошибка при обновлении поста: {e}"})

@app.delete("/api/posts/{id}")
def delete_post(id: int, db: Session = Depends(get_db)):
    """Удаляем пост по id"""
    post = db.query(Post).filter(Post.id == id).first()
    if post is None:
        return JSONResponse(status_code=404, content={"message": "Пост не найден"})

    try:
        db.delete(post)
        db.commit()
        return {"message": f"Пост '{post.title}' удален"}
    except Exception as e:
        db.rollback()
        return JSONResponse(status_code=400, content={"message": f"Ошибка при удалении поста: {e}"})

if __name__ == "__main__":
    """запуск"""
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)