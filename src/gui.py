import os
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter.scrolledtext import ScrolledText
import threading
import queue
from io import BufferedIOBase
from extra import extract_nkpack


class Application:

    root: tk.Tk

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("NKPack Extractor")
        self.root.geometry("800x600")
        self.root.minsize(400, 200)
        # Allow the main grid cell to expand so widgets inside mainframe can stretch
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(0, weight=1)

        mainframe = tk.Frame(self.root)
        mainframe.grid(
            column=0,
            row=0,
            padx=10,
            pady=10,
            sticky=(tk.N, tk.W, tk.E, tk.S),
        )
        mainframe.grid_columnconfigure(0, weight=1)

        # keep top labels fixed; Entries/buttons use normal weight
        mainframe.grid_rowconfigure(0, weight=0)
        mainframe.grid_rowconfigure(1, weight=0)
        mainframe.grid_rowconfigure(2, weight=0)
        mainframe.grid_rowconfigure(3, weight=0)

        label = tk.Label(mainframe, text="选择 nkpack 文件:")
        label.grid(column=0, row=0, sticky=tk.W)

        self.file_path = tk.Entry(mainframe)
        self.file_path.grid(column=0, row=1, sticky=(tk.W, tk.E))

        browse_button = tk.Button(mainframe, text="浏览", command=self.browse_file)
        browse_button.grid(column=1, row=1, sticky=tk.W)

        label_output = tk.Label(mainframe, text="选择输出目录:")
        label_output.grid(column=0, row=2, sticky=tk.W)

        self.output_dir = tk.Entry(mainframe)
        self.output_dir.grid(column=0, row=3, sticky=(tk.W, tk.E))

        browse_output_button = tk.Button(
            mainframe, text="浏览", command=self.browse_output_dir
        )
        browse_output_button.grid(column=1, row=3, sticky=tk.W)

        self.extract_button = tk.Button(
            mainframe, text="解包", command=self.extract_nkpack
        )
        self.extract_button.grid(column=0, row=4, sticky=tk.W)

        label_log = tk.Label(mainframe, text="日志:")
        label_log.grid(column=0, row=5, columnspan=2, sticky=tk.W)

        self.log_area = ScrolledText(mainframe, height=10, wrap=tk.WORD)
        self.log_area.grid(
            column=0, row=6, columnspan=2, sticky=(tk.N, tk.S, tk.E, tk.W)
        )
        mainframe.grid_rowconfigure(6, weight=1)

        self.log_queue = queue.Queue()

    def browse_file(self):
        filename = filedialog.askopenfilename(filetypes=[("NKPack files", "*.nkpack")])
        if filename:
            self.file_path.delete(0, tk.END)
            self.file_path.insert(0, filename)
        if self.output_dir.get() == "":
            self.output_dir.insert(0, os.path.join(os.path.dirname(filename), "output"))

    def browse_output_dir(self):
        directory = filedialog.askdirectory()
        if directory:
            self.output_dir.delete(0, tk.END)
            self.output_dir.insert(0, directory)

    def extract_nkpack(self):
        nkpack_file = self.file_path.get()
        output_dir = self.output_dir.get()

        if not nkpack_file or not output_dir:
            messagebox.showerror("错误", "请确保选择了 nkpack 文件和输出目录。")
            return

        self.extract_button.config(state=tk.DISABLED)
        self.log_area.delete(1.0, tk.END)
        self.root.after(100, self._process_log_queue)

        # start background worker to avoid blocking the mainloop
        worker = threading.Thread(
            target=self._extract_worker,
            args=(nkpack_file, output_dir),
            daemon=True,
        )
        worker.start()

    def _process_log_queue(self):
        lines = []
        done = False
        while not self.log_queue.empty():
            try:
                (action, text) = self.log_queue.get_nowait()
                if action == "log":
                    lines.append(text)
                elif action == "done":
                    done = True
            except queue.Empty:
                break
        if lines:
            self.log_area.insert(tk.END, "\n".join(lines) + "\n")
            self.log_area.see(tk.END)
        if done:
            self.extract_button.config(state=tk.NORMAL)
            return
        # keep polling the queue periodically on the main thread
        self.root.after(10, self._process_log_queue)

    def log(self, message: str):
        self.log_queue.put(("log", message))

    def _extract_worker(self, nkpack_file: str, output_dir: str):
        # DON'T modify tkinter widgets from a background thread.
        # The button is disabled before this thread starts; re-enable it on the main thread when done.
        try:
            self.log(f"开始解包: {nkpack_file} -> {output_dir}")
            with open(nkpack_file, "rb") as f:
                extract_nkpack(f, output_dir, self.log)
            self.log("解包完成。")
        except Exception as e:
            self.log(f"解包失败: {e}")
        finally:
            self.log_queue.put(("done", ""))

    def run(self):
        self.root.mainloop()


def main():
    app = Application()
    app.run()


if __name__ == "__main__":
    main()
