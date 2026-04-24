import tkinter as tk
from tkinter import messagebox, filedialog, simpledialog
import json
import xml.etree.ElementTree as ET
import hashlib
import os


USERS_FILE = "users.json"

def load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)


def hash_password(password: str) -> str:
    return hashlib.sha1(password.encode("utf-8")).hexdigest()  # [web:909]

class AuthWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Авторизация")
        self.resizable(False, False)

        self.users = load_users()

        tk.Label(self, text="Логин:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        tk.Label(self, text="Пароль:").grid(row=1, column=0, padx=5, pady=5, sticky="e")

        self.login_var = tk.StringVar()
        self.pass_var = tk.StringVar()

        tk.Entry(self, textvariable=self.login_var).grid(row=0, column=1, padx=5, pady=5)
        tk.Entry(self, textvariable=self.pass_var, show="*").grid(row=1, column=1, padx=5, pady=5)

        tk.Button(self, text="Войти", command=self.do_login).grid(row=2, column=0, columnspan=2, pady=5)
        tk.Button(self, text="Регистрация", command=self.do_register).grid(row=3, column=0, columnspan=2, pady=5)

    def do_login(self):
        login = self.login_var.get().strip()
        pwd = self.pass_var.get()
        if not login or not pwd:
            messagebox.showerror("Ошибка", "Введите логин и пароль")
            return

        if login not in self.users:
            messagebox.showerror("Ошибка", "Пользователь не найден")
            return

        if self.users[login] != hash_password(pwd):
            messagebox.showerror("Ошибка", "Неверный пароль")
            return

        self.destroy()
        root = tk.Tk()
        app = LibraryApp(root)
        root.mainloop()

    def do_register(self):
        login = self.login_var.get().strip()
        pwd = self.pass_var.get()
        if not login or not pwd:
            messagebox.showerror("Ошибка", "Введите логин и пароль для регистрации")
            return

        if login in self.users:
            messagebox.showerror("Ошибка", "Такой логин уже существует")
            return

        self.users[login] = hash_password(pwd)
        save_users(self.users)
        messagebox.showinfo("Успех", "Пользователь зарегистрирован, теперь можно войти")

class LibraryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Библиотечная система")
        self.authors = []  # {"name","country","years":[...]}
        self.books = []    # {"author","title","pages","publisher","year"}

        self.create_widgets()

    def create_widgets(self):
        # Авторы
        tk.Label(self.root, text="Авторы").grid(row=0, column=0)
        self.authors_listbox = tk.Listbox(self.root, width=50)
        self.authors_listbox.grid(row=1, column=0, rowspan=6, padx=5, pady=5)

        # Книги
        tk.Label(self.root, text="Книги").grid(row=0, column=1)
        self.books_listbox = tk.Listbox(self.root, width=50)
        self.books_listbox.grid(row=1, column=1, rowspan=6, padx=5, pady=5)

        # Кнопки для авторов
        tk.Button(self.root, text="Добавить автора", command=self.add_author).grid(row=7, column=0, sticky="w", padx=5, pady=2)
        tk.Button(self.root, text="Добавить автора из файла", command=self.add_author_from_file).grid(row=8, column=0, sticky="w", padx=5, pady=2)
        tk.Button(self.root, text="Сохранить автора", command=self.save_author).grid(row=9, column=0, sticky="w", padx=5, pady=2)

        # Кнопка для книг
        tk.Button(self.root, text="Добавить книгу", command=self.add_book).grid(row=7, column=1, sticky="w", padx=5, pady=2)

    # авторы

    def add_author(self):
        win = tk.Toplevel(self.root)
        win.title("Новый автор")
        win.resizable(False, False)

        tk.Label(win, text="Имя:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        tk.Label(win, text="Страна:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        tk.Label(win, text="Годы жизни (через пробел):").grid(row=2, column=0, sticky="e", padx=5, pady=5)

        name_var = tk.StringVar()
        country_var = tk.StringVar()
        years_var = tk.StringVar()

        tk.Entry(win, textvariable=name_var).grid(row=0, column=1, padx=5, pady=5)
        tk.Entry(win, textvariable=country_var).grid(row=1, column=1, padx=5, pady=5)
        tk.Entry(win, textvariable=years_var).grid(row=2, column=1, padx=5, pady=5)

        def save():
            name = name_var.get().strip()
            country = country_var.get().strip()
            years_str = years_var.get().strip()
            if not name or not years_str:
                messagebox.showerror("Ошибка", "Имя и годы жизни обязательны")
                return
            try:
                years = list(map(int, years_str.split()))
            except ValueError:
                messagebox.showerror("Ошибка", "Годы жизни должны быть числами через пробел")
                return

            author = {"name": name, "country": country, "years": years}
            self.authors.append(author)
            self.authors_listbox.insert(tk.END, name)
            win.destroy()

        tk.Button(win, text="Сохранить", command=save).grid(row=3, column=0, columnspan=2, pady=10)

    def add_author_from_file(self):
        path = filedialog.askopenfilename(
            title="Выберите файл автора",
            filetypes=[("JSON или XML", "*.json *.xml"), ("Все файлы", "*.*")]
        )
        if not path:
            return

        try:
            if path.lower().endswith(".json"):
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)  # [web:908]
                name = data.get("name")
                country = data.get("country")
                years = data.get("years", [])
            elif path.lower().endswith(".xml"):
                tree = ET.parse(path)
                root = tree.getroot()
                name = root.findtext("name")
                country = root.findtext("country")
                years_el = root.find("years")
                years = []
                if years_el is not None:
                    born = years_el.get("born")
                    died = years_el.get("died")
                    if born:
                        years.append(int(born))
                    if died:
                        years.append(int(died))
            else:
                messagebox.showerror("Ошибка", "Поддерживаются только JSON и XML")
                return

            if not name:
                raise ValueError("В файле нет имени автора")

            author = {"name": name, "country": country, "years": years}
            self.authors.append(author)
            self.authors_listbox.insert(tk.END, name)
            messagebox.showinfo("Готово", "Автор добавлен из файла")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось прочитать файл: {e}")

    def save_author(self):
        selected_index = self.authors_listbox.curselection()
        if not selected_index:
            messagebox.showwarning("Внимание", "Выберите автора")
            return

        author = self.authors[selected_index[0]]
        fmt = simpledialog.askstring("Формат", "Выберите формат (json/xml):")
        if not fmt:
            return
        fmt = fmt.strip().lower()

        if fmt == "json":
            path = filedialog.asksaveasfilename(
                title="Сохранить автора как JSON",
                defaultextension=".json",
                filetypes=[("JSON", "*.json"), ("Все файлы", "*.*")]
            )
            if not path:
                return
            with open(path, "w", encoding="utf-8") as f:
                json.dump(author, f, ensure_ascii=False, indent=2)
        elif fmt == "xml":
            path = filedialog.asksaveasfilename(
                title="Сохранить автора как XML",
                defaultextension=".xml",
                filetypes=[("XML", "*.xml"), ("Все файлы", "*.*")]
            )
            if not path:
                return
            root = ET.Element("author")
            ET.SubElement(root, "name").text = author["name"]
            ET.SubElement(root, "country").text = author["country"]
            years_el = ET.SubElement(root, "years")
            if len(author["years"]) > 0:
                years_el.set("born", str(author["years"][0]))
            if len(author["years"]) > 1:
                years_el.set("died", str(author["years"][1]))
            tree = ET.ElementTree(root)
            tree.write(path, encoding="utf-8", xml_declaration=True)
        else:
            messagebox.showerror("Ошибка", "Нужно ввести json или xml")
            return

        messagebox.showinfo("Готово", "Автор сохранён")

    # книжки

    def add_book(self):
        if not self.authors:
            messagebox.showwarning("Внимание", "Сначала добавьте автора")
            return

        win = tk.Toplevel(self.root)
        win.title("Новая книга")
        win.resizable(False, False)

        tk.Label(win, text="Автор:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        tk.Label(win, text="Название:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        tk.Label(win, text="Страниц:").grid(row=2, column=0, sticky="e", padx=5, pady=5)
        tk.Label(win, text="Издательство:").grid(row=3, column=0, sticky="e", padx=5, pady=5)
        tk.Label(win, text="Год издания:").grid(row=4, column=0, sticky="e", padx=5, pady=5)

        author_names = [a["name"] for a in self.authors]
        author_var = tk.StringVar(value=author_names[0])
        tk.OptionMenu(win, author_var, *author_names).grid(row=0, column=1, padx=5, pady=5, sticky="w")

        title_var = tk.StringVar()
        pages_var = tk.StringVar()
        pub_var = tk.StringVar()
        year_var = tk.StringVar()

        tk.Entry(win, textvariable=title_var).grid(row=1, column=1, padx=5, pady=5)
        tk.Entry(win, textvariable=pages_var).grid(row=2, column=1, padx=5, pady=5)
        tk.Entry(win, textvariable=pub_var).grid(row=3, column=1, padx=5, pady=5)
        tk.Entry(win, textvariable=year_var).grid(row=4, column=1, padx=5, pady=5)

        def save():
            title = title_var.get().strip()
            if not title:
                messagebox.showerror("Ошибка", "Название обязательно")
                return
            try:
                pages = int(pages_var.get()) if pages_var.get().strip() else None
                year = int(year_var.get()) if year_var.get().strip() else None
            except ValueError:
                messagebox.showerror("Ошибка", "Страницы и год должны быть числами")
                return

            book = {
                "author": author_var.get(),
                "title": title,
                "pages": pages,
                "publisher": pub_var.get().strip(),
                "year": year
            }
            self.books.append(book)
            display = f"{book['title']} ({book['author']}, {book['year'] or 'год ?'})"
            self.books_listbox.insert(tk.END, display)
            win.destroy()

        tk.Button(win, text="Сохранить", command=save).grid(row=5, column=0, columnspan=2, pady=10)


def run_task_2():
    auth = AuthWindow()
    auth.mainloop()


if __name__ == "__main__":
    run_task_2()
