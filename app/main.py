from fastapi import FastAPI, HTTPException, File, UploadFile, Form, Depends
from app.schemas import PostCreate
from app.db import Post, create_db_and_tables, get_async_session
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager 
from sqlalchemy import select
from app.images import imagekit
from imagekitio.models.UploadFileRequestOptions import UploadFileRequestOptions  
import shutil
import os
import uuid
import tempfile



@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    yield 
     
 
app = FastAPI(lifespan=lifespan)

# upload api to posts the files 
# feed api to get the files 

@app.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    caption: str = Form(),
    session: AsyncSession = Depends(get_async_session)
):
    
    temp_file_path = None

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as temp_file:
             temp_file_path = temp_file.name
             shutil.copyfileobj(file.file, temp_file)

        upload_result = imagekit.upload_file(
            file=open(temp_file_path, "rb"),
            file_name=file.filename,
            options=UploadFileRequestOptions(
                use_unique_file_name=True,
                tags=["backend-upload"]
            )
        )

        if upload_result.response_metadata.http_status_code == 200:

            post = Post(
                caption=caption,
                url=upload_result.url,
                filetype="video" if file.content_type.startswith("video/") else "image",
                filename=upload_result.name
            )

            session.add(post)
            await session.commit()
            await session.refresh(post)
            return post
    
    except Exception as e:
        raise HTTPException (status_code=500, detail=str(e))
    finally:
        if temp_file_path and os.path.exists(temp_file_path):
            os.unlink(temp_file_path)
        file.file.close()

@app.get("/feed")
async def get_feed(
    session: AsyncSession = Depends(get_async_session)
):
    result = await session.execute(select(Post).order_by(Post.created_at.desc()))
    posts = [row[0] for row in result.all()]

    posts_data = []
    for post in posts:
        posts_data.append({
             "id": str(post.id),
             "caption": post.caption,
             "url": post.url,
             "filetype": post.filetype,
             "filename": post.filename,
             "created_at": post.created_at.isoformat()
        })
    
    return  {"posts": posts_data}


@app.delete("/posts/{post_id}")
async def delete_post(post_id : str, session : AsyncSession = Depends(get_async_session)):
    try:
        post_uuid = uuid.UUID(post_id)
        result = await session.execute(select(Post).where(Post.id == post_uuid))
        post = result.scalars().first()

        if not post:
            raise HTTPException(status_code=404, detail="Post not found")
        
        await session.delete(post)
        await session.commit()

        return{
            "success": True, "message": "Post deleted successfully"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))







# text_posts = {
#     1: {"title": "Morning Thoughts", "content": "Starting the day with gratitude."},
#     2: {"title": "Tech Update", "content": "Just tried a new AI app, and it's impressive!"},
#     3: {"title": "Daily Motivation", "content": "Keep moving forward, even when it’s hard."},
#     4: {"title": "Book Review", "content": "Finished reading an amazing mystery novel today."},
#     5: {"title": "Life Tip", "content": "Drink more water and take short breaks often."},
#     6: {"title": "Weekend Plans", "content": "Heading to the mountains for some fresh air."},
#     7: {"title": "Random Thought", "content": "Why do we always take sunsets for granted?"},
#     8: {"title": "Movie Night", "content": "Rewatching an old favorite with friends."},
#     9: {"title": "Fitness Goal", "content": "Just completed a 5K run this morning!"},
#     10: {"title": "Mindful Moment", "content": "Slowing down to appreciate small joys today."}
# }

# @app.get("/posts")
# def getPosts(limit: int = None ):
#     if limit:
#         return list(text_posts.values())[:limit]

#     return text_posts 


# # id dynamic value -  
# @app.get("/posts/{id}") 
# def getparticularpost(id: int):
#     if id not in text_posts:
#         raise HTTPException(status_code=404, detail="Post Not Found")

#     return text_posts.get(id)


# @app.post("/posts")
# def create_post(post: PostCreate) -> PostCreate:
#      new_post = {"title": post.title, "content": post.content }
#      text_posts[max(text_posts)+1] = new_post
#      return new_post


# @app.get("/helloworld")
# def helloworld():
#     return {"message": "hello World"}


