import os
from uuid import uuid4
from typing import List, Optional

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from fastapi import Depends, FastAPI, HTTPException, Query, UploadFile
from PIL import Image, UnidentifiedImageError
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database import Book, get_db

app = FastAPI(title="Personal Library API")


class BookData(BaseModel):
    title: str = Field(min_length=1)
    author: str = Field(min_length=1)
    year: int = Field(ge=1800, le=2025)


class BookResult(BookData):
    id: int
    cover_url: Optional[str]


def find_book(book_id, db):
    book = db.get(Book, book_id)
    if book is None:
        raise HTTPException(404, "Book not found")
    return book


@app.post("/books/", response_model=BookResult, status_code=201)
def create_book(book: BookData, db: Session = Depends(get_db)):
    row = Book(title=book.title, author=book.author, year=book.year)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@app.get("/books/", response_model=List[BookResult])
def get_books(skip: int = Query(0, ge=0), limit: int = Query(20, ge=1),
              db: Session = Depends(get_db)):
    return db.query(Book).order_by(Book.id).offset(skip).limit(limit).all()


@app.get("/books/author/{author}", response_model=List[BookResult])
def search_author(author: str, db: Session = Depends(get_db)):
    return db.query(Book).filter(Book.author.icontains(author, autoescape=True)).order_by(Book.id).all()


@app.get("/books/year/{start_year}/{end_year}", response_model=List[BookResult])
def filter_years(start_year: int, end_year: int, db: Session = Depends(get_db)):
    if start_year > end_year:
        raise HTTPException(400, "Start year must come first")
    return db.query(Book).filter(Book.year.between(start_year, end_year)).order_by(Book.id).all()


@app.get("/books/{book_id}", response_model=BookResult)
def get_book(book_id: int, db: Session = Depends(get_db)):
    return find_book(book_id, db)


@app.put("/books/{book_id}", response_model=BookResult)
def update_book(book_id: int, book: BookData, db: Session = Depends(get_db)):
    row = find_book(book_id, db)
    row.title = book.title
    row.author = book.author
    row.year = book.year
    db.commit()
    return row


@app.delete("/books/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db)):
    row = find_book(book_id, db)
    db.delete(row)
    db.commit()
    return {"message": "Book deleted"}


@app.post("/books/{book_id}/cover", response_model=BookResult)
def upload_cover(book_id: int, file: UploadFile, db: Session = Depends(get_db)):
    book = find_book(book_id, db)
    try:
        with Image.open(file.file) as picture:
            formats = {"JPEG": "jpg", "PNG": "png"}
            if picture.format not in formats:
                raise HTTPException(400, "Choose a JPEG or PNG cover")
            extension = formats[picture.format]
            content_type = Image.MIME[picture.format]
            picture.verify()
    except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError):
        raise HTTPException(400, "Choose a valid JPEG or PNG cover")

    bucket = os.getenv("LIBRARY_BUCKET")
    if not bucket:
        raise HTTPException(503, "Set LIBRARY_BUCKET before uploading a cover")
    key = f"covers/{book_id}-{uuid4().hex}.{extension}"
    file.file.seek(0)
    try:
        boto3.client("s3").upload_fileobj(file.file, bucket, key,
                                          ExtraArgs={"ContentType": content_type})
    except (BotoCoreError, ClientError):
        raise HTTPException(503, "Cover upload failed. Check the S3 bucket and credentials.")
    book.cover_url = f"s3://{bucket}/{key}"
    db.commit()
    return book
