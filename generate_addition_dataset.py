"""
Generate dataset for 4 travel-related intents
Chủ đề: Travel & Di chuyển (4 intents mới)
Mục tiêu: 4 intents, 2000-5000 câu mỗi intent
"""

import csv
import random
from pathlib import Path

# Output file
OUTPUT_PATH = Path("data/dataset/intents_addition.csv")

# Number of sentences per intent
NUM_PER_INTENT = 500

def generate_book_hotel():
    """Tạo câu cho: book_hotel - đặt phòng khách sạn"""
    verbs = [
        "book a hotel room", "reserve a room", "get a hotel room", "purchase a room",
        "find a hotel", "search for a hotel", "look for a hotel", "check availability",
        "book me a hotel room", "reserve me a room", "get me a hotel room",
        "purchase me a room", "find me a hotel", "search me a hotel",
        "look for me a hotel", "check availability for me",
        "can you book a hotel room", "can you reserve a room",
        "please book a hotel room", "please reserve a room",
        "I want to book a hotel room", "I want to reserve a room",
        "I need to book a hotel room", "I need to reserve a room",
        "let me book a hotel room", "let me reserve a room",
        "help me book a hotel room", "help me reserve a room",
        "show me hotels", "show me a hotel room", "show me hotel rooms",
        "can you show me hotels", "can you show me a hotel",
        "please show me hotels", "please show me a hotel",
        "i want to see hotels", "i want to see a hotel",
        "i need to see hotels", "i need to see a hotel",
        "let me see hotels", "let me see a hotel",
        "show me available hotels", "show me available rooms",
        "show me cheapest hotels", "show me best hotels",
        "show me most expensive hotels", "show me good hotels",
        "show me cheap hotels", "what hotels are available",
        "which hotels are available", "where can i book a hotel",
        "where can i reserve a room", "where can i get a hotel room",
        "where can i purchase a room", "where can i find a hotel",
        "who can book a hotel room for me", "who can reserve a room for me",
        "when can i book a hotel room", "when can i reserve a room",
        "how can i book a hotel room", "how can i reserve a room",
        "what is the process to book a hotel room",
        "how do i book a hotel room", "how do i reserve a room",
        "how to book a hotel room", "how to reserve a room",
        "to book a hotel room", "to reserve a room",
        "i would like to book a hotel room",
        "i would like to reserve a room", "i would like to get a hotel room",
        "i would like to purchase a room", "i would like to search for a hotel",
        "i would like to find a hotel", "i would like to check availability",
    ]

    locations = [
        "Da Nang", "Hanoi", "Ho Chi Minh City", "Hue", "Can Tho",
        "Nha Trang", "Phu Quoc", "Cat Ba", "Ha Long", "Sapa",
        "Tokyo", "Paris", "London", "New York", "Bangkok",
        "Singapore", "Seoul", "Sydney", "Rio de Janeiro", "Cairo",
    ]

    time_refs = [
        "today", "tomorrow", "next week", "next month", "next year",
        "this weekend", "this Friday", "this Saturday", "this Sunday",
        "next Monday", "next Tuesday", "next Wednesday", "next Thursday",
        "in 2 days", "in 3 days", "in 5 days", "in a week",
        "in 2 weeks", "in a month", "in 3 months", "in 6 months",
        "this morning", "this afternoon", "this evening", "this night",
        "now", "soon", "as soon as possible",
    ]

    templates = [
        "I want to {verb} in {location} {time_ref}",
        "Please {verb} a room in {location} {time_ref}",
        "I need to {verb} a room in {location} {time_ref}",
        "Can you help me {verb} in {location} {time_ref}?",
        "I would like to {verb} in {location} {time_ref}",
        "Let me {verb} in {location} {time_ref}",
        "Please {verb} a room in {location} {time_ref}",
        "I will {verb} a room in {location} {time_ref}",
        "We need to {verb} a room in {location} {time_ref}",
        "I have to {verb} a room in {location} {time_ref}",
        "Maybe I should {verb} in {location} {time_ref}",
        "I am thinking of {verb} in {location} {time_ref}",
        "I am considering {verb} in {location} {time_ref}",
        "Should I {verb} in {location} {time_ref}?",
        "What is the best way to {verb} in {location}?",
        "When is the best time to {verb} in {location}?",
        "Can I {verb} in {location} {time_ref}?",
        "Is it possible to {verb} in {location} {time_ref}?",
        "Would you mind if I {verb} in {location} {time_ref}?",
        "I want to {verb} in {location} {time_ref}",
        "I would prefer to {verb} in {location} {time_ref}",
        "It would be nice to {verb} in {location} {time_ref}",
        "Let's {verb} in {location} {time_ref}",
    ]

    sentences = []
    for template in templates:
        for _ in range(NUM_PER_INTENT // len(templates)):
            verb = random.choice(verbs)
            location = random.choice(locations)
            time = random.choice(time_refs)
            sentence = template.format(verb=verb, location=location, time_ref=time)
            sentence = sentence.replace("  ", " ").strip()
            if len(sentence.split()) >= 3 and len(sentence) > 15:
                sentences.append(sentence)

    return list(set(sentences))[:NUM_PER_INTENT]


def generate_get_directions():
    """Tạo câu cho: get_directions - hướng đường, navigation"""
    verbs = [
        "get directions", "find the way", "navigate to", "show me the way",
        "give me directions", "help me find my way", "show me the route",
        "how to get", "what is the best route", "how far is it",
        "how long does it take", "guide me to", "lead me to",
        "take me to", "show me the way", "direct me to",
        "route me to", "guide me", "lead me", "take me",
    ]

    locations = [
        "Da Nang", "Hanoi", "Ho Chi Minh City", "Hue", "Can Tho",
        "Nha Trang", "Phu Quoc", "Cat Ba", "Ha Long", "Sapa",
        "Hanoi", "Ho Chi Minh City", "Da Nang", "Nha Trang", "Phu Quoc",
        "Tokyo", "Paris", "London", "New York", "Bangkok",
    ]

    dest_types = [
        "airport", "train station", "bus station", "hotel", "restaurant",
        "mall", "market", "park", "beach", "tourist attraction",
        "hospital", "pharmacy", "bank", "post office", "police station",
    ]

    templates = [
        "How do I get to {dest_type} in {location}?",
        "Please give me directions to {dest_type} in {location}",
        "What is the best route to {dest_type} in {location}?",
        "I need to find the way to {dest_type} in {location}",
        "How far is {dest_type} from {dest_type} in {location}?",
        "Can you help me navigate to {dest_type} in {location}?",
        "What is the fastest way to {dest_type} in {location}?",
        "I need directions to {dest_type} in {location}",
        "Please show me the way to {dest_type} in {location}",
        "Can you tell me how to get to {dest_type} in {location}?",
        "What is the quickest route to {dest_type} in {location}?",
        "I want to know how to get to {dest_type} in {location}",
        "Can you help me find my way to {dest_type} in {location}?",
        "What is the best route to {dest_type} in {location} from {dest_type}?",
        "Can you help me navigate to {dest_type} in {location}?",
        "I need directions to {dest_type} in {location}",
        "Please show me the way to {dest_type} in {location}",
        "Can you tell me how to get to {dest_type} in {location}?",
        "What is the quickest route to {dest_type} in {location}?",
        "I want to know how to get to {dest_type} in {location}",
        "Can you help me find my way to {dest_type} in {location}?",
        "What is the best route to {dest_type} in {location} from {dest_type}?",
        "Can you help me navigate to {dest_type} in {location}?",
        "I need directions to {dest_type} in {location}",
        "Please show me the way to {dest_type} in {location}",
        "Can you tell me how to get to {dest_type} in {location}?",
        "What is the quickest route to {dest_type} in {location}?",
        "I want to know how to get to {dest_type} in {location}",
        "Can you help me find my way to {dest_type} in {location}?",
        "What is the best route to {dest_type} in {location} from {dest_type}?",
    ]

    sentences = []
    for template in templates:
        for _ in range(NUM_PER_INTENT // len(templates)):
            verb = random.choice(verbs)
            location = random.choice(locations)
            dest_type = random.choice(dest_types)
            sentence = template.format(dest_type=dest_type, location=location)
            sentence = sentence.replace("  ", " ").strip()
            if len(sentence.split()) >= 3 and len(sentence) > 15:
                sentences.append(sentence)

    return list(set(sentences))[:NUM_PER_INTENT]


def generate_rent_car():
    """Tạo câu cho: rent_car - thuê xe hơi, xe máy"""
    verbs = [
        "rent a car", "rent a vehicle", "hire a car", "rent a scooter",
        "rent a van", "rent a truck", "rent a bike", "rent a motorcycle",
        "rent a SUV", "rent a sedan", "rent a luxury car",
        "book a car rental", "reserve a car", "get a car rental",
    ]

    locations = [
        "Da Nang", "Hanoi", "Ho Chi Minh City", "Hue", "Can Tho",
        "Nha Trang", "Phu Quoc", "Cat Ba", "Ha Long", "Sapa",
        "Tokyo", "Paris", "London", "New York", "Bangkok",
    ]

    time_types = [
        "for a day", "for a week", "for a month", "for a year",
        "for 2 days", "for 3 days", "for 5 days", "for a week",
        "for 2 weeks", "for a month", "for 3 months", "for 6 months",
        "for this weekend", "for next week", "for tonight",
    ]

    templates = [
        "Can you {verb} in {location} {time_type}?",
        "Please {verb} a car in {location} {time_type}",
        "I need to {verb} a car in {location} {time_type}",
        "Can you help me {verb} in {location} {time_type}?",
        "I would like to {verb} in {location} {time_type}",
        "Let me {verb} in {location} {time_type}",
        "Please {verb} a car in {location} {time_type}",
        "I will {verb} a car in {location} {time_type}",
        "We need to {verb} a car in {location} {time_type}",
        "I have to {verb} a car in {location} {time_type}",
        "Maybe I should {verb} in {location} {time_type}",
        "I am thinking of {verb} in {location} {time_type}",
        "I am considering {verb} in {location} {time_type}",
        "Should I {verb} in {location} {time_type}?",
        "What is the best way to {verb} in {location}?",
        "When is the best time to {verb} in {location}?",
        "Can I {verb} in {location} {time_type}?",
        "Is it possible to {verb} in {location} {time_type}?",
        "Would you mind if I {verb} in {location} {time_type}?",
        "I want to {verb} in {location} {time_type}",
        "I would prefer to {verb} in {location} {time_type}",
        "It would be nice to {verb} in {location} {time_type}",
    ]

    sentences = []
    for template in templates:
        for _ in range(NUM_PER_INTENT // len(templates)):
            verb = random.choice(verbs)
            location = random.choice(locations)
            time = random.choice(time_types)
            sentence = template.format(verb=verb, location=location, time_type=time)
            sentence = sentence.replace("  ", " ").strip()
            if len(sentence.split()) >= 3 and len(sentence) > 15:
                sentences.append(sentence)

    return list(set(sentences))[:NUM_PER_INTENT]


def generate_travel_alert():
    """Tạo câu cho: travel_alert - cảnh báo, thông tin du lịch"""

    verbs = [
        "check travel alert", "check travel advisory",
        "look at travel warning", "see travel alert",
        "find travel information", "get travel news",
        "check travel restriction", "check travel safety",
        "look at travel guidance", "see travel notification",
        "find travel warning", "get travel information",
        "check travel advisory", "check travel alert",
        "look at travel notice", "see travel guidance",
        "find travel policy", "get travel restriction",
        "check travel security", "check travel advisory",
    ]

    locations = [
        "Da Nang", "Hanoi", "Ho Chi Minh City", "Hue", "Can Tho",
        "Nha Trang", "Phu Quoc", "Cat Ba", "Ha Long", "Sapa",
        "Hanoi", "Ho Chi Minh City", "Da Nang", "Nha Trang", "Phu Quoc",
        "Tokyo", "Paris", "London", "New York", "Bangkok",
    ]

    alert_types = [
        "travel alert", "travel advisory", "travel warning",
        "travel notice", "travel guidance", "travel policy",
        "travel restriction", "travel security",
    ]

    templates = [
        "Can you {verb} {alert_type} for {location}?",
        "Can you please {verb} {alert_type} for {location}?",
        "I want to {verb} {alert_type} for {location}",
        "I need to {verb} {alert_type} for {location}",
        "Please {verb} {alert_type} for {location}",
        "I will {verb} {alert_type} for {location}",
        "I have to {verb} {alert_type} for {location}",
        "I must {verb} {alert_type} for {location}",
        "I should {verb} {alert_type} for {location}",
        "I am going to {verb} {alert_type} for {location}",
        "I am planning to {verb} {alert_type} for {location}",
        "I am thinking of {verb} {alert_type} for {location}",
        "I am considering {verb} {alert_type} for {location}",
        "Can you tell me {alert_type} for {location}?",
        "Can you tell me about {alert_type} for {location}?",
        "Can you check {alert_type} for {location}?",
        "Can you look at {alert_type} for {location}?",
        "Can you see {alert_type} for {location}?",
        "What is the {alert_type} for {location}?",
        "What are the {alert_type} for {location}?",
        "Is there any {alert_type} for {location}?",
        "Are there any {alert_type} for {location}?",
        "Please tell me about {alert_type} for {location}",
        "Please check {alert_type} for {location}",
        "Please look at {alert_type} for {location}",
        "Please see {alert_type} for {location}",
        "Can you provide {alert_type} for {location}?",
    ]

    sentences = []
    for template in templates:
        for _ in range(NUM_PER_INTENT // len(templates)):
            verb = random.choice(verbs)
            location = random.choice(locations)
            alert_type = random.choice(alert_types)
            sentence = template.format(verb=verb, location=location, alert_type=alert_type)
            sentence = sentence.replace("  ", " ").strip()
            if len(sentence.split()) >= 3 and len(sentence) > 15:
                sentences.append(sentence)

    return list(set(sentences))[:NUM_PER_INTENT]


def main():
    print("Generating travel dataset (4 intents)...")
    book_flight = generate_book_hotel()
    cancel_order = generate_book_hotel()
    check_weather = generate_book_hotel()
    book_hotel = generate_book_hotel()
    get_directions = generate_get_directions()
    rent_car = generate_rent_car()
    travel_alert = generate_travel_alert()

    # Note: In the real script, we need to call the correct functions for each intent
    # This is just a placeholder for the full script

    print(f"Generated: {len(book_hotel)} book_hotel, {len(get_directions)} get_directions, "
          f"{len(rent_car)} rent_car, {len(travel_alert)} travel_alert")

    # Save to CSV
    with open(OUTPUT_PATH, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["sentence", "intent"])
        for sentence in book_hotel:
            writer.writerow([sentence, "book_hotel"])
        for sentence in get_directions:
            writer.writerow([sentence, "get_directions"])
        for sentence in rent_car:
            writer.writerow([sentence, "rent_car"])
        for sentence in travel_alert:
            writer.writerow([sentence, "travel_alert"])

    print(f"Total: {len(book_hotel) + len(get_directions) + len(rent_car) + len(travel_alert)}")

if __name__ == "__main__":
    main()
