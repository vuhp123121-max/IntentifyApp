# Ngưỡng phát: huấn luyện + test + web UI localhost
# Chạy: .venv311/Scripts/python.exe train_all.py

import subprocess
import sys
import os
import time

PROJECT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "."))
VENV_PYTHON = os.path.join(PROJECT_DIR, ".venv311", "Scripts", "python.exe")
PYTHON_COMMAND = [VENV_PYTHON, "-X", "utf8"]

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
        [*PYTHON_COMMAND, "train_enhanced.py"],
        "Huấn luyện mô hình 12 intent từ CSV chuẩn, giữ riêng các split validation và test.",
    ):
        print("❌ Train thất bại, dừng!")
        sys.exit(1)

    # 2. Test model
    if not run_step(
        "TEST_MODEL",
        [*PYTHON_COMMAND, "test.py", "--expanded", "--expanded-split", "test"],
        "Đánh giá 2.500 câu intent mới chưa dùng trong huấn luyện.",
    ):
        print("❌ Đánh giá thất bại, dừng trước khi mở giao diện.")
        sys.exit(1)

    # 3. Run UI
    print("=" * 60)
    print("▶ BƯỚC: RUN_UI")
    print("   Web UI chạy tại http://127.0.0.1:5000")
    print("   Mở địa chỉ trên trong trình duyệt; nhấn Ctrl+C để dừng server.")
    print("-" * 60)

    try:
        ui_result = subprocess.run([*PYTHON_COMMAND, "ui.py"], cwd=PROJECT_DIR)
    except KeyboardInterrupt:
        print("\n✅ UI đã thoát.")
        ui_result = None
    except Exception as e:
        print(f"⚠️  UI xuất hiện lỗi (có thể đã chạy thành công): {e}")
        sys.exit(1)

    if ui_result is not None and ui_result.returncode != 0:
        print(f"❌ UI thất bại (exit code: {ui_result.returncode}).")
        sys.exit(ui_result.returncode)

    print()
    print("=" * 60)
    print("🎉 TOÀN BỘ PIPELINE HOÀN THÀNH!")
    print("=" * 60)


if __name__ == "__main__":
    main()
