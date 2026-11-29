import json
import os

import requests
import typer

app = typer.Typer()
API_URL = os.getenv("LIBRARY_API_URL", "http://127.0.0.1:8000")


def send(method, path, data=None):
    try:
        response = requests.request(method, API_URL + path, json=data, timeout=10)
    except requests.RequestException as error:
        typer.echo(f"Could not reach the API: {error}", err=True)
        raise typer.Exit(1)
    typer.echo(json.dumps(response.json(), indent=2))
    if not response.ok:
        raise typer.Exit(1)


@app.command()
def create_book(title: str = typer.Option(...), author: str = typer.Option(...),
                year: int = typer.Option(...)):
    send("POST", "/books/", {"title": title, "author": author, "year": year})


@app.command()
def get_books(skip: int = 0, limit: int = 20):
    send("GET", f"/books/?skip={skip}&limit={limit}")


@app.command()
def get_book(book_id: int = typer.Option(...)):
    send("GET", f"/books/{book_id}")


@app.command()
def update_book(book_id: int = typer.Option(...), title: str = typer.Option(...),
                author: str = typer.Option(...), year: int = typer.Option(...)):
    send("PUT", f"/books/{book_id}", {"title": title, "author": author, "year": year})


@app.command()
def delete_book(book_id: int = typer.Option(...)):
    send("DELETE", f"/books/{book_id}")


if __name__ == "__main__":
    app()
