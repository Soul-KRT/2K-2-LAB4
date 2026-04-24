from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, func
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.ext.declarative import declarative_base
Base = declarative_base()
class Author(Base):
    __tablename__ = "authors"
    id = Column(Integer, primary_key=True)
    name = Column(String)          # "Фамилия Имя"
    country = Column(String)
    birth_year = Column(Integer)   # год рождения
    death_year = Column(Integer)   # год смерти

    books = relationship("Book")   # связь один-ко-многим [web:911]


class Book(Base):
    __tablename__ = "books"
    id = Column(Integer, primary_key=True)
    author_id = Column(Integer, ForeignKey("authors.id"))
    title = Column(String)
    pages = Column(Integer)
    publisher = Column(String)
    year = Column(Integer)
    author = relationship("Author")


def run_task_3():
    engine = create_engine("sqlite:///library.db")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()

    # Программно задаём X, Y и N
    X = 1800
    Y = 1900
    N_pages = 300
    N_books = 2

    # 1) фамилии (имена) авторов, родившихся между X и Y
    authors_between_years = (
        session.query(Author)
        .filter(Author.birth_year >= X, Author.birth_year <= Y)
        .all()
    )

    # 2) все книги авторов из России
    books_by_russian_authors = (
        session.query(Book)
        .join(Author)
        .filter(Author.country == "Russia")
        .all()
    )

    # 3) все книги с количеством страниц > N
    books_with_more_pages = (
        session.query(Book)
        .filter(Book.pages > N_pages)
        .all()
    )

    # 4) все авторы с числом книг > N
    authors_with_more_books = (
        session.query(Author)
        .join(Book)
        .group_by(Author.id)
        .having(func.count(Book.id) > N_books)
        .all()
    )  # GROUP BY + HAVING [web:919]

    print(f"Авторы, родившиеся между {X} и {Y}:")
    for a in authors_between_years:
        print(a.name)

    print("\nКниги авторов из России:")
    for b in books_by_russian_authors:
        print(b.title, "-", b.author.name)

    print(f"\nКниги с количеством страниц > {N_pages}:")
    for b in books_with_more_pages:
        print(b.title, b.pages)

    print(f"\nАвторы с числом книг > {N_books}:")
    for a in authors_with_more_books:
        print(a.name)

    session.close()


if __name__ == "__main__":
    run_task_3()
