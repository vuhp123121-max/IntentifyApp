"""
Data Augmentation cho Intentify
Sử dụng nlpaug để tăng số lượng dữ liệu
Tạo notebook: intents_augmented.csv
"""

import csv
import re
from pathlib import Path

# Install requirements: pip install nlpaug nltk

import nlpaug.augmenter.word as naw


def clean_text(text: str) -> str:
    """Làm sạch câu sau augmentation"""
    text = re.sub(r'\s+', ' ', text).strip()
    text = re.sub(r'[.!?]+', '.', text)
    return text


def load_dataset(filepath: str) -> tuple:
    """Đọc dataset từ file CSV"""
    sentences = []
    intents = []
    with open(filepath, 'r', encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f)
        header = next(reader)
        for row in reader:
            if len(row) >= 2:
                sentences.append(row[0])
                intents.append(row[1])
    return sentences, intents


def save_dataset(sentences: list, intents: list, output_path: str):
    """Lưu dataset vào file CSV"""
    with open(output_path, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['sentence', 'intent'])
        for sentence, intent in zip(sentences, intents):
            writer.writerow([sentence, intent])
    print(f"Đã lưu {len(sentences)} câu vào {output_path}")


def augment_dataset(
    input_path: str,
    output_path: str,
    augment_ratio: float = 1.0,
    verbose: bool = True
) -> dict:
    """
    Áp dụng data augmentation cho toàn bộ dataset.

    Args:
        input_path: Đường dẫn file dataset gốc
        output_path: Đường dẫn file dataset sau augmentation
        augment_ratio: Tỉ lệ tăng cường (0.5 = gấp đôi dataset)
        verbose: Hiển thị log
    """
    # Load dataset gốc
    sentences, intents = load_dataset(input_path)
    print(f"Đọc {len(sentences)} câu từ {input_path}")

    # Tạo augmenters
    augmenters = {
        'delete': naw.RandomWordAug(action='delete', aug_p=0.2, aug_min=1, aug_max=2, verbose=False),
        'swap': naw.RandomWordAug(action='swap', aug_p=0.2, aug_min=1, aug_max=2, verbose=False),
        'substitute': naw.SynonymAug(aug_src='wordnet', verbose=False),
    }

    # Tạo augment
    augmented_data = []  # (sentence, intent)
    processed = 0

    for idx, (sentence, intent) in enumerate(zip(sentences, intents)):
        if (idx + 1) % 100 == 0:
            print(f"  Đang làm việc với câu {idx+1}/{len(sentences)}...")

        # Luôn giữ câu gốc
        augmented_data.append((sentence, intent))

        # Tạo augmentations
        for aug_type, augmenter in augmenters.items():
            try:
                result = augmenter.augment(sentence)
                if isinstance(result, list):
                    result = result[0]
                result = clean_text(result)
                if result and len(result.split()) >= 3:
                    augmented_data.append((result, intent))
            except Exception as e:
                print(f"  Lỗi augment {aug_type}: {e}")

    # Lấy mẫu từ kết quả
    result_sentences = []
    result_intents = []

    for sentence, intent in augmented_data:
        if len(sentence.split()) >= 3 and len(sentence) > 15:
            result_sentences.append(sentence)
            result_intents.append(intent)

    # Giới hạn số lượng
    target_count = int(len(sentences) * (1 + augment_ratio))
    if len(result_sentences) > target_count:
        result_sentences = result_sentences[:target_count]
        result_intents = result_intents[:target_count]

    # Save
    save_dataset(result_sentences, result_intents, output_path)

    # Thống kê
    intent_counts = {}
    for intent in result_intents:
        intent_counts[intent] = intent_counts.get(intent, 0) + 1

    print(f"\nTổng số câu sau augmentation: {len(result_sentences)}")
    print("Phân phối intent:")
    for intent, count in sorted(intent_counts.items()):
        print(f"  {intent}: {count} ({count/len(result_sentences)*100:.1f}%)")

    return {
        'input': input_path,
        'output': output_path,
        'original_count': len(sentences),
        'augmented_count': len(result_sentences),
        'increase_ratio': len(result_sentences) / len(sentences),
        'intents': intent_counts
    }


def merge_datasets(file_paths: list, output_path: str):
    """
    Gộp nhiều dataset thành một.
    """
    all_sentences = []
    all_intents = []

    for file_path in file_paths:
        s, i = load_dataset(file_path)
        all_sentences.extend(s)
        all_intents.extend(i)

    # Loại bỏ trùng lặp
    unique = set()
    unique_sentences = []
    unique_intents = []

    for sentence, intent in zip(all_sentences, all_intents):
        key = (sentence, intent)
        if key not in unique:
            unique.add(key)
            unique_sentences.append(sentence)
            unique_intents.append(intent)

    save_dataset(unique_sentences, unique_intents, output_path)
    print(f"Gộp {len(all_sentences)} câu từ {len(file_paths)} file -> {len(unique_sentences)} câu duy nhất")


if __name__ == "__main__":
    print("=" * 60)
    print("DATA AUGMENTATION TOOL")
    print("=" * 60)

    INPUT_FILE = "data/dataset/intents_enhanced.csv"
    OUTPUT_FILE = "data/dataset/intents_augmented.csv"
    AUG_RATIO = 2.0

    print(f"Đọc dataset từ: {INPUT_FILE}")
    print(f"Sau augmentation: {AUG_RATIO}x dữ liệu gốc")
    print("-" * 60)

    result = augment_dataset(
        input_path=INPUT_FILE,
        output_path=OUTPUT_FILE,
        augment_ratio=AUG_RATIO
    )

    print("\n" + "=" * 60)
    print("HOÀN THÀNH!")
    print(f"Tổng số câu: {result['original_count']} → {result['augmented_count']}")
    print(f"Tăng: {result['increase_ratio']:.2f}x")
    print("=" * 60)
