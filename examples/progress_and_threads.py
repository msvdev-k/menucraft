"""
Прогресс-бар, многопоточный вывод логов и виджет FileSizeLabel.
Запуск: python examples/progress_and_threads.py
"""

import random
import threading
import time

from menucraft import Action, CLIApp, FileSizeLabel, MenuBar, output


def download_simulation() -> bool:
    """Имитация загрузки файлов с выводом логов поверх прогресс-бара."""
    files = [
        ("archive_2026.tar.gz", 48_234_496),
        ("database_dump.sql", 125_829_120),
        ("readme_notes.txt", 840),
        ("backup_image.iso", 2_684_354_560),
    ]

    output.print("\nНачинаем загрузку пакетов...\n")
    total_bytes = 0

    with output.progress(clear=False):
        for idx, (filename, size) in enumerate(files, 1):
            label = FileSizeLabel(size)
            output.print(f"[{idx}/{len(files)}] Скачивание {filename} ({label})...")

            # Имитируем пошаговую загрузку файла
            start_pct = int((idx - 1) / len(files) * 100)
            end_pct = int(idx / len(files) * 100)
            for pct in range(start_pct, end_pct + 1):
                output.progress_update(pct)
                time.sleep(0.03)

            total_bytes += size

    output.print(f"\nЗагрузка завершена! Общий объём: {FileSizeLabel(total_bytes)}")
    return True


def multithreaded_processing() -> bool:
    """Демонстрация потокобезопасности output.print() и progress_update()."""
    output.print("\nЗапуск 3 параллельных обработчиков...\n")
    progress_counter = 0
    lock = threading.Lock()
    total_steps = 60

    def worker(worker_id: int) -> None:
        nonlocal progress_counter
        for step in range(1, 21):
            time.sleep(random.uniform(0.02, 0.06))
            with lock:
                progress_counter += 1
                pct = int(progress_counter / total_steps * 100)
                output.progress_update(pct)
                if step % 10 == 0:
                    output.print(f"[Поток #{worker_id}] Выполнил {step}/20 задач")

    with output.progress(clear=True):
        threads = [threading.Thread(target=worker, args=(i,)) for i in range(1, 4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

    output.print("Все фоновые потоки успешно завершили работу!")
    return True


def main() -> None:
    menu = MenuBar("Менеджер фоновых задач")
    menu.add_action(Action("Симуляция загрузки файлов (FileSizeLabel)", download_simulation))
    menu.add_action(Action("Многопоточная обработка с общим прогрессом", multithreaded_processing))

    app = CLIApp("Асинхронный вывод и прогресс", menu)
    app.run()


if __name__ == "__main__":
    main()
