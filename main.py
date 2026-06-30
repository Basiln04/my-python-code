import threading
from executor import Executor
from ui.ui import MainWindow


def main():
    # UI起動（超軽量化）
    window = MainWindow()

    # Executor（画像処理担当）
    executor = Executor(window)

    # UIの「選定開始」ボタンに処理を紐付け
    window.set_start_command(lambda: threading.Thread(target=executor.execute).start())

    # UI開始
    window.run()


if __name__ == "__main__":
    main()