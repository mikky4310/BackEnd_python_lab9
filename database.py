"""Работа с базой данных"""

from sqlalchemy import create_engine, ForeignKey
from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, sessionmaker, relationship
from sqlalchemy.exc import IntegrityError

engine = create_engine("mysql+pymysql://nastya:1978290819782908@localhost/lab9", echo = True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass

class User(Base):
    """Таблица Users"""
    __tablename__ = "users"
    id = Column(Integer, primary_key = True, index = True)
    username = Column(String(50), unique = True, index = True)
    email = Column(String(100), unique = True, index = True)
    password = Column(String(100))
    posts = relationship("Post", back_populates = "author", cascade = "all, delete-orphan")

class Post(Base):
    """Таблица Posts"""
    __tablename__ = "posts"
    id = Column(Integer, primary_key = True, index = True)
    title = Column(String(255))
    content = Column(Text)
    user_id = Column(Integer, ForeignKey("users.id"))
    author = relationship("User", back_populates = "posts")

Base.metadata.create_all(bind=engine)

def add():
    """Добавление начальных данных"""
    try:
        with SessionLocal() as db:
            user1 = User(username="Tom Riddle", email="tom@tom.com", password="123123")
            user2 = User(username="Harry Potter", email="potter@potter.com", password="111111")

            db.add_all([user1, user2])
            db.flush()

            post1 = Post(title="Записи Тома", content="Темные заклинания рулят!", user_id=user1.id)
            post4 = Post(title="Дневник Тома", content="Сегодня снова плохой...", user_id=user1.id)
            post2 = Post(title="Записи Гарри", content="Светлая сторона крутая!", user_id=user2.id)

            db.add_all([post1, post2, post4])
            db.commit()

            print("Данные добавлены!")
    except Exception as e:
        print(f"Не удалось добавить данные: {e}")

def extract_users():
    """Извлекает все записи из таблицы Users"""
    try:
        with SessionLocal() as db:
            users = db.query(User).all()
            for user in users:
                print(f"ID: {user.id}\nUsername: {user.username}\nEmail: {user.email}\nКол-во постов: {len(user.posts)}\n")
            return users
    except Exception as e:
        print(f"Ошибка при получении пользователей: {e}")

def extract_posts_with_users():
    """Извлекает все записи из таблицы Posts, включая информацию о пользователях"""
    try:
        with SessionLocal() as db:
            posts = db.query(Post).all()
            for post in posts:
                if post.author:
                    author_name = post.author.username
                else:
                    author_name = "Неизвестный пользователь"
                print(f"Пост: '{post.title}'\nАвтор: {author_name}\nСодержимое: {post.content}\n")
    except Exception as e:
        print(f"Ошибка при получении постов: {e}")

def extract_user_post(username):
    """Извлекает записи из таблицы Posts, созданные конкретным пользователем"""
    try:
        with SessionLocal() as db:
            user = db.query(User).filter(User.username == username).first()
            if user:
                print(f"Посты пользователя {username}:")
                for post in user.posts:
                    print(f"  Заголовок: {post.title}\n  Содержание: {post.content}")
            else:
                print(f"Пользователь {username} не найден")
    except Exception as e:
        print(f"Ошибка при получении постов пользователя: {e}")

def update_email(username, new_email):
    """Обновление поля email у пользователя"""
    try:
        with SessionLocal() as db:
            user = db.query(User).filter(User.username == username).first()
            if user:
                user.email = new_email
                db.commit()
                print(f"Email пользователя {username} изменен на {new_email}")
            else:
                print(f"Пользователь {username} не найден")
    except Exception as e:
        print(f"Ошибка при обновлении email: {e}")

def update_post_content(post_title, new_content):
    """Обновление поля content у поста"""
    try:
        with SessionLocal() as db:
            post = db.query(Post).filter(Post.title == post_title).first()
            if post:
                post.content = new_content
                db.commit()
                print(f"Пост '{post_title}' обновлен")
            else:
                print(f"Пост с названием '{post_title}' не найден")
    except Exception as e:
        print(f"Ошибка при обновлении поста: {e}")

def delete_post_by_title(post_title):
    """Удаление одного поста по заголовку"""
    try:
        with SessionLocal() as db:
            post = db.query(Post).filter(Post.title == post_title).first()
            if post:
                db.delete(post)
                db.commit()
                print(f"Пост '{post_title}' удален")
            else:
                print(f"Пост с названием '{post_title}' не найден")
    except Exception as e:
        print(f"Ошибка при удалении поста: {e}")

def delete_user_and_posts(username):
    """Удаление пользователя и всех его постов"""
    try:
        with SessionLocal() as db:
            user = db.query(User).filter(User.username == username).first()
            if user:
                db.delete(user)
                db.commit()
                print(f"Пользователь {username} и все его посты удалены")
            else:
                print(f"Пользователь {username} не найден")
    except Exception as e:
        print(f"Ошибка при удалении пользователя: {e}")

if __name__ == '__main__':
    add()
    pass