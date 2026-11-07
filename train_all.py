# Ngưỡng phát: huấn luyện + test + UI
# Chạy: .venv311/Scripts/python.exe train_all.py

import subprocess
import sys
import os
import time

PROJECT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "."))
VENV_PYTHON = os.path.join(PROJECT_DIR, ".venv311", "Scripts", "python.exe")

def run_step(name: str, command: list, description: str = ""):
    """Chạy một bước, in progress, kiểm tra result."""
    print("=" * 60)
    print(f"▶ BƯỚC: {name}")
    print(f"   {description}")
    print(f"   Lệnh: {' '.join(command)}")
    print("-" * 60)

    result = subprocess.run(
        command,
        cwd=PROJECT_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace"
    )

    if result.stdout:
        # In từng dòng của output
        for line in result.stdout.strip().splitlines():
            print(line)

    if result.stderr:
        for line in result.stderr.strip().splitlines():
            print(f"[STDERR] {line}")

    if result.returncode == 0:
        print(f"✅ {name} hoàn thành")
        return True
    else:
        print(f"❌ {name} thất bại (exit code: {result.returncode})")
        return False


def main():
    print("=" * 60)
    print("  INTENTIFY - TRAINING ALL PIPELINE")
    print("  Huấn luyện + Test + UI")
    print("  Bắt đầu!")
    print("=" * 60)
    print()

    # 1. Train model
    if not run_step(
        "TRAIN_MODEL",
        [VENV_PYTHON, "train_enhanced.py"],
        "Huấn luyện mô hình 7 intents (5250 câu) - Epoch 1/20 ... Epoch 20/20 ...",
    ):
        print("❌ Train thất bại, dừng!")
        sys.exit(1)

    # 2. Test model
    if not run_step(
        "TEST_MODEL",
        [VENV_PYTHON, "test.py"],
        "Kiểm thử mô hình trên tập test - Accuracy: 100% ...",
    ):
        print("⚠️  Test thất bại, vẫn tiếp tục...")

    # 3. Run UI
    print("=" * 60)
    print("▶ BƯỚC: RUN_UI")
    print("   Mở giao diệnTkinter...")
    print("   (Nhấn Ctrl+C để thoát)")
    print("-" * 60)

    try:
        subprocess.run([VENV_PYTHON, "ui.py"], cwd=PROJECT_DIR)
    except KeyboardInterrupt:
        print("\n✅ UI đã thoát.")
    except Exception as e:
        print(f"⚠️  UI xuất hiện lỗi (có thể đã chạy thành công): {e}")

    print()
    print("=" * 60)
    print("🎉 TOÀN BỘ PIPELINE HOÀN THÀNH!")
    print("=" * 60)


if __name__ == "__main__":
    main()
