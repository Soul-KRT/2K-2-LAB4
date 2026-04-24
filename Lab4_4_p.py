from pymongo import MongoClient 
def get_db():
    client = MongoClient("mongodb://localhost:27017/")  # [web:922]
    return client["library_mongo"]
def init_data(db):
    authors = db["authors"]
    books = db["books"]

    if authors.count_documents({}) == 0:
        # авторы
        a1_id = authors.insert_one({
            "name": "Толстой",
            "country": "Russia",
            "birth_year": 1828,
            "death_year": 1910
        }).inserted_id

        a2_id = authors.insert_one({
            "name": "Достоевский",
            "country": "Russia",
            "birth_year": 1821,
            "death_year": 1881
        }).inserted_id

        a3_id = authors.insert_one({
            "name": "Hemingway",
            "country": "USA",
            "birth_year": 1899,
            "death_year": 1961
        }).inserted_id

        # книги
        books.insert_many([
            {"title": "Война и мир", "pages": 1300, "publisher": "Эксмо", "year": 1869, "author_id": a1_id},
            {"title": "Анна Каренина", "pages": 900, "publisher": "АСТ", "year": 1877, "author_id": a1_id},
            {"title": "Преступление и наказание", "pages": 600, "publisher": "Эксмо", "year": 1866, "author_id": a2_id},
            {"title": "Старик и море", "pages": 150, "publisher": "Collier", "year": 1952, "author_id": a3_id},
        ]) 
def run_task_3_mongo():
    db = get_db()
    init_data(db)

    authors = db["authors"]
    books = db["books"]

    # программно задаём X, Y и N
    X = 1800
    Y = 1900
    N_pages = 300
    N_books = 2

    # 1) фамилии (имена) авторов, родившихся между X и Y
    authors_between_years = authors.find({
        "birth_year": {"$gte": X, "$lte": Y}
    })  # фильтр по диапазону [web:922][web:926]

    print(f"Авторы, родившиеся между {X} и {Y}:")
    for a in authors_between_years:
        print(a["name"])

    # 2) все книги авторов из России
    russian_authors = list(authors.find({"country": "Russia"}))
    russian_ids = [a["_id"] for a in russian_authors]

    books_by_russian_authors = books.find({
        "author_id": {"$in": russian_ids}
    })  # поиск по author_id [web:923]

    print("\nКниги авторов из России:")
    for b in books_by_russian_authors:
        # найдём имя автора по id
        author = authors.find_one({"_id": b["author_id"]})
        name = author["name"] if author else "<?>"
        print(b["title"], "-", name)

    # 3) все книги с количеством страниц > N
    books_with_more_pages = books.find({
        "pages": {"$gt": N_pages}
    })

    print(f"\nКниги с количеством страниц > {N_pages}:")
    for b in books_with_more_pages:
        print(b["title"], b["pages"])

    # 4) все авторы с числом книг > N
    pipeline = [
        {"$group": {"_id": "$author_id", "cnt": {"$sum": 1}}},
        {"$match": {"cnt": {"$gt": N_books}}}
    ]  # группировка по author_id и фильтр по количеству [web:928]

    print(f"\nАвторы с числом книг > {N_books}:")
    for doc in books.aggregate(pipeline):
        author = authors.find_one({"_id": doc["_id"]})
        if author:
            print(author["name"], "-", doc["cnt"], "книг(и)")

if __name__ == "__main__":
    run_task_3_mongo()

