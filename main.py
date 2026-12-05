
from fastapi import FastAPI, Depends, HTTPException
from database import engine, SessionLocal
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from pydantic import AliasChoices
import models
import schema
from auth import create_access_token, verify_access_token, oauth2_scheme, get_current_user

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

#DB dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

#login api
@app.post("/login")
def login():
    return {"access_token": create_access_token({"user": "admin"}), "token_type": "bearer"}


#home route
@app.get("/")
def home():
    return {"message": "Blog API is working fine"}

#create Blog(protected)
@app.post("/blog", response_model=schema.BlogResponse)
def create_blog(
    blog: schema.Blogcreate,
    db: Session = Depends(get_db),
    #current_user: str = Depends(get_current_user)
):
    new_blog = models.Blog(
        title=blog.title,
        body=blog.content
    )
    db.add(new_blog)
    db.commit()
    db.refresh(new_blog)

    return new_blog

#read all blogs
@app.get("/blog", response_model=list[schema.BlogResponse])
def get_blogs(db: Session = Depends(get_db)):
    blogs = db.query(models.Blog).all()
    return blogs

#read a single blog
@app.get("/blog/{id}", response_model=schema.BlogResponse)
def get_blog(id: int, db: Session = Depends(get_db)):

    blog = db.query(models.Blog).filter(models.Blog.id == id).first()

    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")
    
    return blog

#update a blog(protected)
@app.put("/blog/{id}", response_model=schema.BlogResponse)
def update_blog(
    id: int,
    blog: schema.Blogcreate,
    db: Session = Depends(get_db),
    user=Depends(verify_access_token)
):
    existing_blog = db.query(models.Blog).filter(
        models.Blog.id == id
    ).first()

    if not existing_blog:
        raise HTTPException(status_code=404, detail="Blog not found")

    existing_blog.title = blog.title
    existing_blog.body = blog.content

    db.commit()
    db.refresh(existing_blog)

    return existing_blog

#delete a blog
@app.delete("/blog/{id}")
def delete_blog(id: int, db: Session = Depends(get_db),user=Depends(verify_access_token)):
    blog = db.query(models.Blog).filter(models.Blog.id == id).first()

    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")

    db.delete(blog)
    db.commit()

    return {"message": "Blog deleted successfully"}


@app.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends()):

    username = form_data.username
    password = form_data.password

    if username == "admin" and password == "1234":
        access_token = create_access_token(
            data={"sub": username}
        )

        return {
            "access_token": access_token,
            "token_type": "bearer"
        }
        
        