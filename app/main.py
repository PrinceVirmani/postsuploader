from fastapi import FastAPI, HTTPException
from app.schemas import PostCreate
from app.db import Post, create_db_and_tables, get_async_session
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager 


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    yield 
     

app = FastAPI(lifespan=lifespan)

text_posts = {
    1: {"title": "Morning Thoughts", "content": "Starting the day with gratitude."},
    2: {"title": "Tech Update", "content": "Just tried a new AI app, and it's impressive!"},
    3: {"title": "Daily Motivation", "content": "Keep moving forward, even when it’s hard."},
    4: {"title": "Book Review", "content": "Finished reading an amazing mystery novel today."},
    5: {"title": "Life Tip", "content": "Drink more water and take short breaks often."},
    6: {"title": "Weekend Plans", "content": "Heading to the mountains for some fresh air."},
    7: {"title": "Random Thought", "content": "Why do we always take sunsets for granted?"},
    8: {"title": "Movie Night", "content": "Rewatching an old favorite with friends."},
    9: {"title": "Fitness Goal", "content": "Just completed a 5K run this morning!"},
    10: {"title": "Mindful Moment", "content": "Slowing down to appreciate small joys today."}
}

@app.get("/posts")
def getPosts(limit: int = None ):
    if limit:
        return list(text_posts.values())[:limit]

    return text_posts 


# id dynamic value -  
@app.get("/posts/{id}") 
def getparticularpost(id: int):
    if id not in text_posts:
        raise HTTPException(status_code=404, detail="Post Not Found")

    return text_posts.get(id)


@app.post("/posts")
def create_post(post: PostCreate) -> PostCreate:
     new_post = {"title": post.title, "content": post.content }
     text_posts[max(text_posts)+1] = new_post
     return new_post


@app.get("/helloworld")
def helloworld():
    return {"message": "hello World"}


