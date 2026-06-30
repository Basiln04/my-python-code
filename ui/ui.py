from pathlib import Path
import threading
import tkinter as tk
from tkinter import ttk, filedialog
import cv2
import numpy as np
from PIL import Image, ImageTk

# ★ 起動時に読み込む初期フォルダ（White指定）
DEFAULT_PHOTO_FOLDER = r"C:\Users\ty091\Desktop\白根幼稚園\コドモン\各クラス"


class MainWindow:

    def __init__(self):

        self.root = tk.Tk()
        self.root.title("PhotoSelector")
        self.root.geometry("800x600")
        self.root.resizable(False, False)

        # UIフレーム構成
        self.left_frame = ttk.Frame(self.root)
        self.left_frame.pack(side="left", fill="y", padx=10, pady=10)

        self.preview_frame = ttk.Frame(self.root)
        self.preview_frame.pack(side="right", fill="both", padx=10, pady=10)

        self.preview_label = ttk.Label(self.preview_frame, text="プレビューなし")
        self.preview_label.pack(expand=True)

        # 写真フォルダ選択
        ttk.Label(self.left_frame, text="写真フォルダ").pack(anchor="w", pady=(10, 5))
        self.photo_folder = tk.StringVar(value=DEFAULT_PHOTO_FOLDER)
        ttk.Entry(self.left_frame, textvariable=self.photo_folder).pack(fill="x")
        ttk.Button(self.left_frame, text="選択", command=self.select_photo_folder).pack(anchor="w", pady=(5, 10))

        # 出力フォルダ選択
        ttk.Label(self.left_frame, text="出力フォルダ").pack(anchor="w", pady=(10, 5))
        self.output_folder = tk.StringVar(value="")
        ttk.Entry(self.left_frame, textvariable=self.output_folder).pack(fill="x")
        ttk.Button(self.left_frame, text="選択", command=self.select_output_folder).pack(anchor="w", pady=(5, 10))

        # 対象クラス
        ttk.Label(self.left_frame, text="対象クラス").pack(anchor="w", pady=(20, 5))
        self.class_frame = ttk.Frame(self.left_frame)
        self.class_frame.pack(anchor="w", fill="x")
        self.class_vars = {}
        self.class_checkbuttons = []

        # ★ 起動時に自動でクラス一覧を読み込む
        threading.Thread(target=self.load_class_folders).start()

        # 選定枚数
        ttk.Label(self.left_frame, text="選定枚数").pack(anchor="w", pady=(20, 5))
        self.select_count = tk.IntVar(value=10)
        ttk.Spinbox(self.left_frame, from_=1, to=100, width=8, textvariable=self.select_count).pack(anchor="w")

        # 実行ボタン
        self.start_button = ttk.Button(self.left_frame, text="選定開始")
        self.start_button.pack(pady=(30, 15), ipadx=30, ipady=8)

        # ステータス
        self.status = tk.StringVar(value="待機中")
        ttk.Label(self.left_frame, textvariable=self.status).pack()
        self.progress = ttk.Progressbar(self.left_frame, maximum=100, mode="determinate")
        self.progress.pack(fill="x", pady=10)

        self.preview_image = None

    def select_photo_folder(self):
        folder = filedialog.askdirectory(title="写真フォルダを選択")
        if folder:
            self.photo_folder.set(folder)
            threading.Thread(target=self.load_class_folders).start()

    def select_output_folder(self):
        folder = filedialog.askdirectory(title="出力フォルダを選択")
        if folder:
            self.output_folder.set(folder)

    def load_class_folders(self):
        # 既存チェックボックスをクリア
        for cb in self.class_checkbuttons:
            cb.destroy()
        self.class_checkbuttons.clear()
        self.class_vars.clear()

        photos_folder = Path(self.photo_folder.get())
        if not photos_folder.exists():
            return

        # フォルダ一覧取得（クラスフォルダだけ）
        folders = sorted(
            [f for f in photos_folder.iterdir() if f.is_dir()],
            key=lambda x: x.name
        )

        if not folders:
            self.root.after(0, lambda: ttk.Label(self.class_frame, text="フォルダ内にクラスがありません").pack(anchor="w"))
            return

        for folder in folders:
            # 表示用は () と （） を除去
            display_name = (
                folder.name
                .split("(")[0]
                .split("（")[0]
                .strip()
            )

            # 内部処理は実際のフォルダ名を使う
            class_name = folder.name

            var = tk.BooleanVar(value=False)
            self.class_vars[class_name] = var

            cb = ttk.Checkbutton(
                self.class_frame,
                text=display_name,  # ← 表示は加工済み
                variable=var,
                command=lambda f=folder: self.update_preview(f)
            )

            self.class_checkbuttons.append(cb)
            self.root.after(0, lambda c=cb: c.pack(anchor="w", padx=10))

    def update_preview(self, folder: Path):
        # jpg / jpeg / png / bmp / webp だけを対象にする
        files = sorted(
            [f for f in folder.iterdir() if f.is_file() and f.suffix.lower() in [".jpg", ".jpeg", ".png", ".bmp", ".webp"]],
            key=lambda x: x.name
        )

        if not files:
            self.preview_label.config(text="画像なし", image="")
            return

        threading.Thread(target=self._load_preview_image, args=(files[0],)).start()

    def _load_preview_image(self, file_path: Path):
        try:
            with open(file_path, "rb") as f:
                data = np.frombuffer(f.read(), np.uint8)
            img = cv2.imdecode(data, cv2.IMREAD_COLOR)
            if img is None:
                raise Exception("OpenCV failed to load image")
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            img = cv2.resize(img, (500, 500))
            pil_img = Image.fromarray(img)
            tk_img = ImageTk.PhotoImage(pil_img)
            self.preview_image = tk_img
            self.root.after(0, lambda: self.preview_label.config(image=tk_img, text=""))
        except Exception:
            self.root.after(0, lambda: self.preview_label.config(text="読み込み失敗", image=""))

    def get_selected_classes(self):
        return [name for name, var in self.class_vars.items() if var.get()]

    def get_select_count(self):
        return self.select_count.get()

    def get_photo_folder(self):
        return self.photo_folder.get()

    def get_output_folder(self):
        return self.output_folder.get()

    def set_progress(self, value, text):
        self.progress["value"] = value
        self.status.set(text)
        self.root.update_idletasks()

    def disable_start(self):
        self.start_button.config(state="disabled")

    def enable_start(self):
        self.start_button.config(state="normal")

    def set_start_command(self, command):
        self.start_button.config(command=command)

    def run(self):
        self.root.mainloop()