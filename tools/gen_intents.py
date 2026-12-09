"""Generate balanced, deterministic English examples for five new intents.

Offline only. Existing canonical rows are preserved byte-for-byte; generated
rows are appended as CSV records, while split assignments are saved separately.
"""
from __future__ import annotations

import argparse
import csv
import io
import random
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "dataset"
LABELS = ("check_visa", "plan_trip", "check_baggage", "modify_booking", "out_of_scope")
DIFFICULTY_COUNTS = {"easy": 2000, "medium": 2000, "hard": 1000}

# Each label has ten openers crossed with ten request forms: 100 distinct
# sentence templates per difficulty. Slots add further natural variation.
OPENERS = {
"easy": ["Please", "Can you", "Could you", "I need to", "I want to", "Help me",
         "Tell me how to", "I would like to", "Would you", "Please help me"],
"medium": ["I am travelling soon, and", "For my upcoming journey,", "As I prepare to travel,",
            "I will be away next month, so", "I am arranging a trip, and", "Before I leave,",
            "I have a travel question, and", "As part of my travel plans,", "I am getting ready to go abroad, and",
            "Since my departure is approaching,"] ,
"hard": ["My plans have changed at short notice, and", "I am sorting out several details before departure, so",
          "Although the main arrangements are in place,", "I have checked a few travel options, but",
          "With two destinations on the itinerary,", "I am travelling with my family next month, and",
          "The booking is mostly settled; however,", "After comparing the available arrangements,",
          "I will be abroad for a few weeks, and", "Because the journey includes a connection,"]}

DESTINATIONS = ["Japan", "Canada", "France", "Vietnam", "Australia", "Italy", "Spain", "Thailand", "Kenya", "Brazil",
                "Germany", "South Korea", "New Zealand", "Mexico", "Portugal", "Singapore", "Turkey", "Ireland", "India", "Norway",
                "Tokyo", "Osaka", "Vancouver", "Montreal", "Paris", "Lyon", "Hanoi", "Da Nang", "Sydney", "Perth", "Rome", "Milan",
                "Madrid", "Seville", "Bangkok", "Chiang Mai", "Nairobi", "Mombasa", "Sao Paulo", "Rio de Janeiro", "Berlin", "Munich",
                "Seoul", "Busan", "Auckland", "Wellington", "Mexico City", "Oaxaca", "Lisbon", "Porto", "Istanbul", "Izmir", "Dublin",
                "Cork", "Mumbai", "Jaipur", "Oslo", "Bergen", "Prague", "Vienna", "Cairo", "Marrakesh"]
DATES = ["in May", "next month", "on 14 June", "this winter", "in early September", "over the school break",
         "from 3 to 18 July", "later this year", "next Tuesday", "during the first week of August"]
PEOPLE = ["one adult", "two adults", "my partner and me", "our family of four", "three colleagues", "my parents and me"]
AIRLINES = ["Northstar Air", "Blue Coast Airways", "Cedar Airlines", "MetroJet", "Sunbird Air", "the airline",
           "Silver Wing", "Coastal Air", "Maple Jet", "Cloudline", "Eastern Skies", "Westland Airways", "Bright Air", "Red River Airlines",
           "Greenfield Air", "Pacific Link", "Cityhopper", "Northern Star", "Island Airways", "Golden Route", "Swift Air", "Bluebird Jet",
           "Mountain Air", "Oceanic Airways", "Capital Connect", "Morning Star Air", "Evergreen Airlines", "United Europe", "Air Vista",
           "Skybridge", "Horizon Air", "RiverJet", "Sunrise Airways", "Silver Coast", "Aero North", "Jetway", "Cloud Nine Air",
           "Southern Cross", "Eastwind", "West Coast Jet", "Global Wings", "Local Air", "Continental Link", "Aurora Airways", "City Air",
           "Regional Express", "Highland Air", "Blue Horizon", "Starline", "TravelAir", "Nexus Airways"]
DATES_CHANGE = ["the following Monday", "two days later", "the first week of June", "18 August", "a later date", "the day before"]

TASKS = {
"check_visa": {
"easy": ["check visa rules for {dest}", "find out if I need a visa for {dest}", "check entry visa requirements for {dest}",
"see whether a visa is needed to visit {dest}", "learn how to apply for a visa for {dest}", "check the visa rules before visiting {dest}",
"ask about a tourist visa for {dest}", "find the visa application steps for {dest}", "check how long a visa for {dest} takes",
"confirm visa requirements for my trip to {dest}"],
"medium": ["could you explain whether {people} need a tourist visa for {dest} {date}", "please check which visa documents are required to enter {dest} {date}",
"would you tell me how early to apply for a visitor visa for {dest}", "I would like to know whether a short stay in {dest} requires a visa",
"could you compare the visitor visa rules for {dest} and {dest2}", "please explain how to renew my tourist visa before travelling to {dest}",
"would you check if my passport needs a visa sticker for {dest}", "I am unsure which visa category covers a two week visit to {dest}",
"could you list the entry permit documents for {dest} for {people}", "please clarify whether a transit visa is needed when changing planes in {dest}"],
"hard": ["My passport is valid for eight months and I will stay in {dest} for twelve days; could you check the visitor visa rules and application time?",
"We are visiting {dest} and {dest2} on one trip, so please explain whether our short stop in each country needs a separate visa.",
"I already hold a residence permit for {dest2}, but my holiday ends in {dest}; could you clarify which visa or entry permission applies?",
"Our flight connects in {dest} before continuing to {dest2}; can you check whether leaving the airport for six hours means I need a transit visa?",
"My partner has a different passport from mine, and we are staying in {dest} for three weeks; could you compare the visitor visa rules for us?",
"The trip is booked for {date}, but my visa appointment is close to departure; please explain the usual processing time and required documents for {dest}.",
"I am visiting relatives in {dest} and may add a few days in {dest2}; could you clarify whether a tourist visa allows both parts of the journey?",
"We have separate passports and one child travelling with us to {dest}; could you check whether each traveller needs an individual visa application?",
"My visa for {dest} expires shortly before our return through {dest2}; could you explain whether the expiry date affects entry or the connecting flight?",
"I can enter {dest2} without a permit, but the itinerary includes a long layover in {dest}; please check if that changes the transit visa requirement."]},
"plan_trip": {
"easy": ["plan a trip to {dest}", "make a travel plan for {dest}", "suggest places to visit in {dest}", "help me plan a holiday in {dest}",
"build a short itinerary for {dest}", "find things to do in {dest}", "plan a weekend break in {dest}", "suggest a route around {dest}",
"organise a sightseeing trip in {dest}", "help choose stops for a trip to {dest}"],
"medium": ["could you plan a five day visit to {dest} with time for museums and local food", "please suggest a relaxed route through {dest} and {dest2}",
"would you prepare a simple itinerary for {people} visiting {dest}", "I would like ideas for a family holiday in {dest} {date}",
"could you recommend what to see in {dest} during a three day stop", "please arrange a balanced travel schedule with city and nature stops in {dest}",
"would you help us choose activities for a week in {dest} without rushing", "I need a practical sightseeing plan for {dest} using public transport",
"could you suggest a travel route from {dest} to {dest2} with interesting stops", "please draft an itinerary for {people} visiting {dest} for the first time"],
"hard": ["We land in {dest} on Friday, have two free days, then continue to {dest2}; could you shape a relaxed itinerary with one cultural stop and time to rest?",
"My parents walk slowly and I enjoy museums, so please plan a four day visit to {dest} that balances easy transport, history, and quiet breaks.",
"I have already booked accommodation in {dest} and {dest2}, but not the days between; could you suggest a sensible route without repeating long journeys?",
"We are travelling with a teenager and a young child, and the weather may be warm; can you map out varied activities in {dest} with indoor options?",
"Our train reaches {dest} late on Monday and leaves for {dest2} on Thursday morning; please organise the useful sightseeing time without overloading us.",
"I prefer local markets and outdoor places to famous attractions, while my friend wants landmarks; could you create a fair two day plan for {dest}?",
"The group includes four people with different interests and only one rental car; can you suggest a route around {dest} with flexible stops and short drives?",
"We may add either {dest2} or an extra night in {dest}; please compare how each choice would affect a ten day itinerary and travel pace.",
"I arrive at noon, need a quiet first evening, and leave before sunrise on day five; could you plan realistic activities around those limits in {dest}?",
"We want to see both coast and countryside in {dest}, but have no fixed hotel after the first night; please suggest an order that avoids backtracking."]},
"check_baggage": {
"easy": ["check baggage rules for {airline}", "find the carry on bag limit for {airline}", "ask about checked baggage fees on {airline}", "check how many bags I can take on {airline}",
"find the luggage weight limit for {airline}", "see if {airline} includes a cabin bag", "check baggage allowance on my {airline} flight", "ask what size suitcase {airline} allows",
"find out whether {airline} charges for bags", "check {airline} rules for extra luggage"],
"medium": ["could you check the cabin bag size and weight limit on {airline}", "please explain whether one checked suitcase is included on my flight",
"would you tell me the extra baggage charge for a trip with {airline}", "I need to know if a small backpack counts as my personal item",
"could you clarify the luggage allowance for {people} on an international flight", "please check whether sports equipment can go in checked baggage",
"would you compare the baggage limits for economy and business tickets on {airline}", "I am carrying a musical instrument and need to know the cabin baggage rules",
"could you tell me the fee for a suitcase that is over the weight limit", "please confirm how many carry on items each traveller may bring"],
"hard": ["Our family has three suitcases and two cabin bags for a connecting journey; could you check the weight allowance and fees for both parts with {airline}?",
"I paid for a basic fare and will carry a laptop backpack plus a small case; please clarify which item counts as personal baggage and whether either costs extra.",
"The suitcase is within the size limit but may be two kilos too heavy, and we change planes in {dest}; could you explain the likely excess baggage charge?",
"I am taking a folded pushchair for my child and one checked case; would you check whether the stroller is included in the normal baggage allowance?",
"My ticket includes a connection operated by another carrier, so please confirm whether the checked bag limit and cabin bag size stay the same throughout.",
"We are travelling with a guitar and regular luggage, and I would rather keep the instrument nearby; can you explain cabin storage rules and any extra fee?",
"One passenger has a light fare while the others have standard tickets; could you compare their checked baggage allowance and tell us how extra bags are charged?",
"The return flight is with {airline} and the outbound flight is with a partner carrier; please check the baggage limit for each leg before we pack.",
"I have a large sports bag, a standard suitcase, and a small backpack; could you clarify which pieces count toward the checked and hand luggage limits?",
"We may buy gifts during our stay in {dest}; please explain the weight allowance now and the fee if our return bags are heavier."]},
"modify_booking": {
"easy": ["change my booking date to {change_date}", "move my flight to {change_date}", "modify my hotel reservation in {dest}", "change the name on my booking to {name}",
"update passenger details for {airline}", "change my departure time on {date}", "move my reservation to {change_date}", "correct a booking mistake for {dest}",
"change one traveller on my booking for {date}", "update my travel booking to {change_date}"],
"medium": ["could you move my flight from {date} to {change_date} if a seat is available", "please change the hotel dates but keep the same room type",
"would you update the passenger name after a spelling mistake on the ticket", "I need to change the return date without cancelling the whole booking",
"could you help me switch to an earlier departure on {airline}", "please add one traveller to my existing reservation if possible",
"would you change the contact details attached to my booking", "I would like to move our hotel stay by two nights and keep the same guests",
"could you change the destination on my current ticket from {dest} to {dest2}", "please update my seat and meal choices on the existing reservation"],
"hard": ["My work meeting has moved by one day, but the hotel and outbound flight are already confirmed; could you change only my return flight to {change_date}?",
"I noticed one letter is wrong in my child's name while the other three passengers are correct; please explain how to amend the existing booking without replacing it.",
"We are still travelling to {dest}, although our return from {dest2} needs to move to the following weekend; could you check changes to both connected reservations?",
"The room is booked for two nights and our train arrives late, so I only need the first date shifted while the guests and room remain unchanged.",
"I booked the wrong departure time for {people} and spotted it before payment was fully processed; can you update this reservation rather than start over?",
"My colleague can no longer travel, while the rest of our group is keeping the same itinerary; could you change that passenger's details on the booking?",
"The ticket should show my full passport name, and the frequent flyer number is also missing; please tell me how to correct both details in this reservation.",
"Our holiday dates moved from {date} to {change_date}, but the destination and number of guests are fixed; could you adjust the booking and explain any fee?",
"I want to keep the same flight and hotel, but change the traveller's contact number and selected seat; could you update those details together?",
"The first leg now arrives later than expected, making the connection too short; can you move the second flight in my current itinerary to a safer time?"]},
"out_of_scope": {
"easy": ["tell me a {joke} joke", "what is the weather in {weather_place} today", "calculate {number} times {number2}", "write a {language} function to sort a list", "recommend a {dish} recipe",
"what should I eat for {meal}", "explain how to treat a {symptom}", "say hello in {language}", "tell me a fun fact about {animal}", "help me solve {number} plus {number2}"],
"medium": ["could you explain how to make {dish} soup for dinner", "please help me fix an error in my {language} code", "what is the capital of {country}",
"would you suggest a simple {exercise} for better sleep", "I am choosing between {food} and {food2}, what sounds good", "can you work out the tip on a bill of {number} dollars",
"please write a short birthday message for my {relation}", "could you explain why leaves change colour in {season}", "I have a {symptom}, what home care may help",
"would you recommend a {genre} film to watch this evening"],
"hard": ["I know this is a travel app, but could you debug my {language} script and explain why the loop never reaches its final value?",
"Before we discuss my holiday, can you suggest a vegetarian dinner that uses {food} and {food2}, with vegetables that are in season?",
"The forecast looks rainy in {weather_place}, not at my destination; could you explain how to calculate average rainfall from these monthly figures?",
"I am feeling tired after work rather than after a flight, and I would like general ideas for improving my sleep routine in {season}.",
"We are not asking about a trip; please compare the price of a {device} and a tablet for learning basic coding at home.",
"My neighbour has a garden and wants to grow {herb} and mint, so could you explain whether they need the same amount of sunlight?",
"I have a maths question unrelated to fares: if {number} people share a bill of {amount} dollars equally, how much does each person pay?",
"Could you help me write a polite note to my {relation} about a leaking tap, even though the conversation started with a holiday question?",
"I want to learn a few useful phrases in {language} for a class, but please do not make a travel itinerary or recommend places to visit.",
"This is about a {genre} book I am reading, not a reservation; could you explain the difference between a mystery novel and a science fiction story?"]}}

def normalized(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().casefold()

def fill(text: str, rng: random.Random) -> str:
    airline_names = AIRLINES + [f"{first} {last}" for first in
        ("Amber", "Arbor", "Atlas", "Beacon", "Birch", "Cobalt", "Coral", "Crown", "Crystal", "Dawn", "Delta", "Emerald", "Falcon", "Forest", "Glacier", "Harbor", "Jade", "Kingfisher", "Lunar", "Meadow", "Nova", "Orchid", "Pioneer", "Quartz", "Silver", "Summit", "Thistle", "Unity", "Valley", "Willow")
        for last in ("Air", "Airways", "Jet", "Wings", "Express", "Connect", "Skies", "Aviation", "Flyer", "Lines", "Travel", "Link", "Flights", "Jetway", "Airlink", "Transit", "Route", "Cloud", "Star", "Coast")]
    values = {"dest": rng.choice(DESTINATIONS), "dest2": rng.choice(DESTINATIONS),
              "date": rng.choice(DATES), "people": rng.choice(PEOPLE), "airline": rng.choice(airline_names),
              "change_date": rng.choice(DATES_CHANGE), "name": rng.choice(["Alex Lee", "Sam Green", "Jamie Brown", "Taylor Smith", "Morgan Reed", "Jordan Kim", "Casey Tran", "Avery Jones", "Riley Chen", "Robin White"]), "joke": rng.choice(["short", "clean", "silly", "clever", "school", "animal", "simple", "work", "knock knock", "bad"]),
              "weather_place": rng.choice(["Hanoi", "Dublin", "Oslo", "my town", "the coast", "central France", "Toronto", "the mountains", "Seoul", "home"]),
              "number": rng.choice(["twelve", "fifteen", "twenty", "nine", "forty", "six", "eighteen", "seven", "thirty", "eleven"]),
              "number2": rng.choice(["eight", "four", "three", "five", "two", "six", "nine", "ten", "seven", "twelve"]),
              "language": rng.choice(["Python", "JavaScript", "Java", "C++", "Ruby", "Go", "French", "Spanish", "Korean", "Italian"]),
              "dish": rng.choice(["pasta", "soup", "rice", "bread", "curry", "salad", "noodle", "cake", "fish", "vegetable"]),
              "meal": rng.choice(["lunch", "breakfast", "dinner", "a quick snack", "a picnic", "a family meal", "a rainy day", "tonight", "work", "the weekend"]),
              "symptom": rng.choice(["headache", "sore throat", "stomach ache", "cold", "cough", "backache", "toothache", "fever", "rash", "sprained ankle"]),
              "country": rng.choice(["Iceland", "Chile", "Greece", "Poland", "Sweden", "Egypt", "Finland", "Belgium", "Nepal", "Argentina", "Denmark", "Croatia", "Morocco", "Peru", "Colombia", "Hungary", "Romania", "Ukraine", "Estonia", "Latvia", "Lithuania", "Uruguay", "Ecuador", "Costa Rica", "Panama", "Malaysia", "Indonesia", "Philippines", "Cambodia", "Laos", "Switzerland", "Austria", "Slovakia", "Serbia", "Bulgaria", "Tunisia", "Ghana", "Nigeria", "Tanzania", "Uganda", "Ethiopia", "Pakistan", "Bangladesh", "Sri Lanka", "Mongolia", "Kazakhstan", "Georgia", "Armenia", "Lebanon", "Jordan"]),
              "exercise": rng.choice(["stretch", "walk", "breathing exercise", "yoga routine", "evening activity", "short workout", "relaxation method", "bedtime habit", "light exercise", "quiet activity"]),
              "food": rng.choice(["pizza", "rice", "soup", "salad", "pasta", "noodles", "sandwiches", "fruit", "curry", "bread"]),
              "food2": rng.choice(["tacos", "vegetables", "fish", "dumplings", "potatoes", "beans", "eggs", "cheese", "chicken", "oats"]),
              "relation": rng.choice(["sister", "brother", "friend", "teacher", "colleague", "cousin", "neighbour", "mother", "father", "team mate"]),
              "season": rng.choice(["autumn", "spring", "summer", "winter", "early autumn", "late spring", "the dry season", "October", "April", "cold weather"]),
              "genre": rng.choice(["comedy", "mystery", "history", "family", "science fiction", "romantic", "action", "documentary", "animated", "classic"]),
              "device": rng.choice(["laptop", "desktop computer", "tablet", "used laptop", "small laptop", "gaming laptop", "light laptop", "work laptop", "new tablet", "basic computer"]),
              "herb": rng.choice(["basil", "parsley", "rosemary", "thyme", "dill", "coriander", "sage", "chives", "oregano", "lemongrass"]),
              "amount": rng.choice(["eighty four", "sixty", "ninety six", "forty five", "one hundred", "seventy two", "fifty", "thirty six", "one hundred twenty", "ninety"]),
              "animal": rng.choice(["cats", "dogs", "elephants", "penguins", "bees", "horses", "owls", "dolphins", "foxes", "turtles"])}
    while values["dest2"] == values["dest"]:
        values["dest2"] = rng.choice(DESTINATIONS)
    return text.format(**values)

def build_templates(label: str, difficulty: str) -> list[str]:
    # Combine 10 opening styles with 10 request constructions for this label.
    cores = TASKS[label][difficulty]
    templates = []
    for opener in OPENERS[difficulty]:
        for core in cores:
            if difficulty == "easy":
                sentence = f"{opener} {core}."
            elif difficulty == "medium":
                sentence = f"{opener} {core}."
            else:
                sentence = f"{opener} {core}"
            templates.append(sentence)
    return templates

def make_rows(existing: set[str], seed: int) -> list[dict[str, str]]:
    rng = random.Random(seed)
    result: list[dict[str, str]] = []
    used = set(existing)
    for label in LABELS:
        for difficulty, count in DIFFICULTY_COUNTS.items():
            templates = build_templates(label, difficulty)
            assert len(set(templates)) >= 100
            bucket: dict[str, dict[str, str]] = {}
            attempts = 0
            while len(bucket) < count and attempts < count * 100:
                template = templates[attempts % len(templates)]
                sentence = fill(template, rng)
                # Easy frames should remain short and explicit; hard frames are
                # kept within the requested 20-35 word band.
                words = sentence.rstrip(".").split()
                if difficulty == "easy" and not (5 <= len(words) <= 10):
                    attempts += 1
                    continue
                if difficulty == "medium" and not (10 <= len(words) <= 20):
                    attempts += 1
                    continue
                if difficulty == "hard" and not (20 <= len(words) <= 35):
                    attempts += 1
                    continue
                key = normalized(sentence)
                if key not in used:
                    bucket[key] = {"sentence": sentence, "intent": label, "difficulty": difficulty}
                    used.add(key)
                attempts += 1
            if len(bucket) < count:
                raise RuntimeError(f"Only generated {len(bucket)} unique {difficulty} rows for {label}.")
            result.extend(bucket.values())
    rng.shuffle(result)
    return result

def read_existing(path: Path) -> tuple[bytes, set[str]]:
    raw = path.read_bytes()
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["sentence", "intent"]:
            raise ValueError(f"Expected sentence,intent columns, found {reader.fieldnames!r}")
        seen = {normalized(row["sentence"]) for row in reader if row.get("sentence")}
    return raw, seen

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=20261201)
    parser.add_argument("--dataset", type=Path, default=DATA / "intents_8intent.csv")
    parser.add_argument("--split-output", type=Path, default=DATA / "intent_expansion_splits.csv")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if args.split_output.exists() and not args.dry_run:
        raise FileExistsError(f"Refusing to append twice because {args.split_output} already exists.")
    original, existing = read_existing(args.dataset)
    rows = make_rows(existing, args.seed)
    counts = Counter(row["intent"] for row in rows)
    assert len(rows) >= 25000 and all(counts[label] >= 5000 for label in LABELS)
    assert len({normalized(row["sentence"]) for row in rows}) == len(rows)
    # Split generated examples 80/10/10 within each label and difficulty.
    rng = random.Random(args.seed)
    groups: dict[tuple[str, str], list[dict[str, str]]] = {}
    for row in rows:
        groups.setdefault((row["intent"], row["difficulty"]), []).append(row)
    split_rows = []
    for group in groups.values():
        rng.shuffle(group)
        n = len(group)
        cut_train, cut_val = int(n * .8), int(n * .9)
        for i, row in enumerate(group):
            split_rows.append({**row, "split": "train" if i < cut_train else "val" if i < cut_val else "test"})
    split_text = {name: {normalized(r["sentence"]) for r in split_rows if r["split"] == name}
                  for name in ("train", "val", "test")}
    assert not (split_text["train"] & split_text["val"] or split_text["train"] & split_text["test"] or split_text["val"] & split_text["test"])
    assert all(row["sentence"].strip() and row["intent"] in LABELS for row in rows)
    if not args.dry_run:
        # Append only: preserve all original dataset bytes and its two-column schema.
        needs_newline = bool(original) and not original.endswith((b"\n", b"\r"))
        additions = io.StringIO(newline="")
        writer = csv.writer(additions, lineterminator="\n")
        writer.writerows((row["sentence"], row["intent"]) for row in rows)
        with args.dataset.open("ab") as stream:
            if needs_newline:
                stream.write(b"\n")
            stream.write(additions.getvalue().encode("utf-8"))
        args.split_output.parent.mkdir(parents=True, exist_ok=True)
        with args.split_output.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=["sentence", "intent", "difficulty", "split"])
            writer.writeheader()
            writer.writerows(split_rows)
    # The split companion is the auditable split assignment; canonical CSV stays two columns.
    split_counts = Counter(r["split"] for r in split_rows)
    print(f"generated={len(rows)} labels={dict(counts)} difficulty={dict(Counter(r['difficulty'] for r in rows))} splits={dict(split_counts)} dry_run={args.dry_run}")

if __name__ == "__main__":
    main()
