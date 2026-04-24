import threading
import time
import requests
import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt  
CHUNK_SIZE = 4096  
class DownloadTask:
    def __init__(self, url, progressbar, percent_label, index):
        self.url = url
        self.progressbar = progressbar
        self.percent_label = percent_label
        self.index = index

        self.total_size = 0
        self.downloaded = 0
        self.finished = False
        self.duration = 0.0
        self.file_size = 0

    def run(self, on_finish):
        if not self.url:
            self.finished = True
            on_finish()
            return

        try:
            start_time = time.time()
            with requests.get(self.url, stream=True) as r:  # [web:936]
                r.raise_for_status()
                self.total_size = int(r.headers.get("Content-Length", 0))
                filename = f"file_{self.index}.bin"
                with open(filename, "wb") as f:
                    for chunk in r.iter_content(chunk_size=CHUNK_SIZE):
                        if not chunk:
                            continue
                        f.write(chunk)
                        self.downloaded += len(chunk)
                        self.file_size = self.downloaded
            self.duration = time.time() - start_time
            self.finished = True
        except Exception as e:
            self.finished = True
            print(f"Ошибка загрузки {self.url}: {e}")
        finally:
            on_finish()


class DownloaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("File downloader")

        self.tasks = []
        self.active_threads = 0
        self.lock = threading.Lock()

        self.create_widgets()
        self.update_ui()

    def create_widgets(self):
        self.url_vars = [tk.StringVar(), tk.StringVar(), tk.StringVar()]

        self.progressbars = []
        self.percent_labels = []

        for i in range(3):
            tk.Label(self.root, text=f"URL {i+1}:").grid(row=i*2, column=0, sticky="w", padx=5, pady=2)
            tk.Entry(self.root, textvariable=self.url_vars[i], width=60).grid(row=i*2, column=1, padx=5, pady=2)

            pb = ttk.Progressbar(self.root, length=400, mode="determinate")
            pb.grid(row=i*2+1, column=1, sticky="w", padx=5, pady=2)
            self.progressbars.append(pb)

            lbl = tk.Label(self.root, text="0 %")
            lbl.grid(row=i*2+1, column=2, sticky="w", padx=5)
            self.percent_labels.append(lbl)

        tk.Button(self.root, text="Start downloading!", command=self.start_downloading).grid(row=6, column=1, pady=10)

    def start_downloading(self):
        urls = [v.get().strip() for v in self.url_vars]
        if not any(urls):
            messagebox.showwarning("Внимание", "Введите хотя бы один URL")
            return

        self.tasks = []
        for i, url in enumerate(urls):
            task = DownloadTask(url, self.progressbars[i], self.percent_labels[i], i + 1)
            self.tasks.append(task)

        self.active_threads = 0
        for task in self.tasks:
            if not task.url:
                continue
            t = threading.Thread(target=task.run, args=(self.on_task_finish,))
            t.daemon = True
            self.active_threads += 1
            t.start()

    def on_task_finish(self):
        with self.lock:
            self.active_threads -= 1
            if self.active_threads == 0:
                self.show_results()

    def update_ui(self):
        for task in self.tasks:
            if task.total_size > 0:
                progress = task.downloaded / task.total_size * 100
                task.progressbar["value"] = progress
                task.percent_label.config(text=f"{progress:.1f} %")
            elif task.url:
                # если размер не известен — просто ставим "?"
                task.percent_label.config(text="...")

        self.root.after(100, self.update_ui)

    def show_results(self):
        # собираем данные только по тем задачам, где был URL
        labels = []
        times = []
        sizes = []

        for i, task in enumerate(self.tasks, start=1):
            if not task.url:
                continue
            labels.append(f"File {i}")
            times.append(task.duration)
            sizes.append(task.file_size)

        if not labels:
            return

        # строим столбчатую диаграмму по времени
        fig, ax1 = plt.subplots()
        x = range(len(labels))
        ax1.bar(x, times)
        ax1.set_xticks(x)
        ax1.set_xticklabels(labels)
        ax1.set_ylabel("Время, с")
        ax1.set_title("Время загрузки файлов")

        # подписи со временем и размером
        for i, (t_val, size) in enumerate(zip(times, sizes)):
            seconds = int(t_val)
            ms = int((t_val - seconds) * 1000)
            text = f"{seconds}s {ms}ms\n{size} байт"
            ax1.text(i, t_val, text, ha="center", va="bottom", fontsize=8)

        plt.show()


def main():
    root = tk.Tk()
    app = DownloaderApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

