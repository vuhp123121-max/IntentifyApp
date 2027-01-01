"""Build a balanced 12-label travel-intent dataset in a reviewable staging CSV."""

import argparse
import csv
import random
import re
import shutil
import unicodedata
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data" / "dataset" / "intents_8intent.csv"
STAGING_PATH = ROOT / "data" / "dataset" / "intents_12labels_staging.csv"
TARGET_PER_LABEL = 1840
SEED = 20261201

INTENTS = (
    "book_flight", "book_hotel", "cancel_order", "check_weather",
    "get_directions", "rent_car", "travel_alert", "check_visa",
    "plan_trip", "check_baggage", "modify_booking", "out_of_scope",
)

CITIES = (
    "Hanoi", "Da Nang", "Hue", "Hoi An", "Bangkok", "Tokyo", "Seoul",
    "Lisbon", "Edinburgh", "Vancouver", "Auckland", "Copenhagen", "Osaka",
    "Porto", "Montreal", "Chiang Mai", "Tallinn", "Krakow", "Quito", "Lima",
    "Jakarta", "Manila", "Taipei", "Helsinki", "Prague", "Reykjavik", "Sydney",
    "Melbourne", "Dublin", "Athens", "Marrakesh", "Nairobi", "Cape Town",
    "Toronto", "New York", "Mexico City", "Santiago", "Delhi", "Kathmandu",
    "Kuala Lumpur", "Singapore", "Amsterdam", "Rome", "Warsaw", "Geneva",
    "Bristol", "Glasgow", "Fukuoka", "Chengdu", "Tbilisi",
)
COUNTRIES = (
    "Japan", "Thailand", "Portugal", "Canada", "Australia", "New Zealand",
    "South Korea", "India", "Vietnam", "France", "Germany", "Italy",
    "Spain", "Ireland", "the United Kingdom", "the United States", "Brazil",
    "Argentina", "Chile", "Kenya", "Morocco", "Turkey", "Georgia", "Nepal",
    "Indonesia", "Malaysia", "Singapore", "the Philippines", "Taiwan", "Finland",
    "Sweden", "Norway", "Denmark", "Poland", "the Czech Republic", "Greece",
    "Mexico", "Peru", "South Africa", "Egypt", "the United Arab Emirates",
    "Saudi Arabia", "Sri Lanka", "Cambodia", "Laos", "Switzerland", "Austria",
    "the Netherlands", "Belgium", "Iceland",
)
DATES = (
    "next Monday", "this Friday", "the first week of August", "October 18",
    "the coming weekend", "September 3", "the last week of May", "January 14",
    "the 21st of July", "next Thursday", "March 9", "early December",
    "the second week of June", "the 12th of April", "late November",
    "the first weekend in October", "February 16", "the final week of March",
    "mid-July", "the 8th of September", "next Wednesday", "the end of June",
    "April 22", "the third week of January", "May 6", "the 19th of August",
)
DURATIONS = (
    "two days", "three nights", "four days", "five nights", "one week",
    "ten days", "a long weekend", "six nights", "twelve days", "a fortnight",
    "three weeks", "the weekend", "four nights", "eight days", "five days",
)
GROUPS = (
    "two travellers", "a family of four", "three colleagues", "one adult and two children",
    "five friends", "a couple", "six passengers", "two older relatives",
    "a group of four students", "three adults", "a family with a young child",
    "two parents and a teenager",
)
NATIONALITIES = (
    "a Canadian citizen", "an Indian citizen", "a Brazilian passport holder",
    "a British national", "a Japanese citizen", "a South African passport holder",
    "an Australian citizen", "a Vietnamese passport holder", "a French national",
    "a New Zealand citizen", "a Kenyan passport holder", "a Mexican citizen",
    "a Turkish passport holder", "a Singaporean citizen", "a German national",
    "a Filipino passport holder", "a Chilean citizen", "a Thai national",
)
ACTIVITIES = (
    "local food markets", "historic buildings", "short nature walks", "art museums",
    "family-friendly activities", "quiet neighbourhoods", "coastal viewpoints",
    "public gardens", "traditional music", "small local galleries", "cycling paths",
    "accessible attractions", "architecture tours", "evening performances",
)
VEHICLES = (
    "compact car", "automatic SUV", "hybrid vehicle", "seven-seat van", "electric car",
    "small motorbike", "family-sized car", "four-wheel-drive vehicle", "scooter",
    "minivan", "hatchback", "motorcycle",
)
TOPICS = (
    "renewable energy", "marine biology", "modern architecture", "compound interest",
    "classical music", "plant-based cooking", "data privacy", "the history of printing",
    "photosynthesis", "basic algebra", "the water cycle", "workplace communication",
    "database design", "healthy sleep habits", "the solar system", "public speaking",
)
LANGUAGES = ("French", "Spanish", "Japanese", "Korean", "Arabic", "German", "Italian", "Mandarin")

# Every entry is an action phrase, so the easy/medium/hard sentence frames remain grammatical.
ACTIONS = {
    "book_flight": {
        "easy": (
            "find a flight from {origin} to {destination} on {date}",
            "show return flights to {destination} for {date}",
            "book a one-way ticket to {destination}",
            "compare morning flights from {origin} to {destination}",
            "reserve two seats on a direct flight to {destination}",
            "check the fare for a flight to {destination}",
            "look for an economy flight from {origin} to {destination}",
            "find a direct flight to {destination} for {date}",
        ),
        "medium": (
            "compare direct and connecting flights from {origin} to {destination} for {group} on {date}",
            "find a return flight that leaves {origin} after work and reaches {destination} before noon",
            "book two seats on a morning service to {destination} while keeping the total fare within {budget}",
            "compare the flight times to {destination} because our arrival day is flexible by one day",
            "find an economy ticket to {destination} with a short connection and a reasonable departure time",
            "reserve seats on a direct service from {origin} to {destination} for the dates in our itinerary",
            "show flights to {destination} that allow us to arrive before our conference begins",
            "compare return fares from {origin} to {destination} for {group} travelling in {date}",
        ),
        "hard": (
            "compare the available return services from {origin} to {destination}, taking the connection time and arrival hour into account",
            "find a flight to {destination} that would still allow {group} to reach the hotel before the evening reception",
            "reserve the most suitable direct service to {destination}, provided the fare remains below {budget}",
            "identify a later departure to {destination} in case the meeting in {origin} runs beyond its scheduled end",
            "compare two flight options to {destination} whose arrival times leave enough room for the onward journey",
            "book the return journey from {destination} to {origin} after checking that both legs match our revised dates",
            "locate a flight to {destination} with a connection long enough for an older passenger to change terminals comfortably",
            "show the lowest available fare to {destination} while preserving the requested travel dates and cabin class",
        ),
    },
    "book_hotel": {
        "easy": (
            "book a hotel room in {city} for {duration}",
            "find a quiet guesthouse in {city}",
            "reserve a family room in {city} from {date}",
            "look for a homestay near the centre of {city}",
            "book two rooms for {group} in {city}",
            "find a hotel with breakfast in {city}",
            "reserve a small apartment in {city} for {duration}",
            "compare hotel rooms near the station in {city}",
        ),
        "medium": (
            "find an accessible hotel room in {city} for {group} arriving on {date}",
            "reserve adjoining rooms in {city} because our family needs separate sleeping areas",
            "compare a serviced apartment and a hotel in {city} for a stay of {duration}",
            "book a quiet room in {city} with a lift and breakfast included for {date}",
            "find accommodation near the conference venue in {city} while keeping the nightly price within {budget}",
            "reserve a ground-floor room in {city} as one guest cannot use the stairs comfortably",
            "look for a homestay in {city} with a kitchen and late check-in for {group}",
            "compare family suites in {city} that can provide a cot before we arrive on {date}",
        ),
        "hard": (
            "secure adjoining rooms in {city} that would allow {group} to stay together without exceeding {budget} per night",
            "find an accessible property in {city} whose lift and bathroom facilities suit an older member of our party",
            "reserve a ground-floor suite in {city}, provided late check-in can be confirmed for our arrival on {date}",
            "compare accommodation near the clinic and the city centre, taking the walking distance and breakfast options into account",
            "book a quiet apartment in {city} with enough space for {group} to work and rest during a {duration} stay",
            "identify a family room in {city} that includes a cot and can be held until our train arrives after midnight",
            "find a hotel in {city} where the room category and step-free access can be confirmed before payment",
            "reserve two rooms on the same floor in {city} without changing the dates already selected for our group",
        ),
    },
    "cancel_order": {
        "easy": (
            "cancel my existing flight booking", "cancel the hotel room I already reserved",
            "cancel my car rental for {date}", "request a refund for my cancelled ticket",
            "cancel the airport transfer already in my account", "stop the hotel reservation for {city}",
            "cancel the tour booking for {date}", "withdraw my existing travel reservation",
        ),
        "medium": (
            "cancel the existing hotel reservation in {city} because our plans have changed",
            "request a refund for the flight ticket I booked for {date}",
            "cancel the rental vehicle that was reserved for {group} in {city}",
            "close my existing airport transfer order after the event was postponed",
            "cancel the booked room for {duration} and confirm which part of the payment is refundable",
            "withdraw the current tour reservation in {city} because the group can no longer attend",
            "cancel the return flight already booked from {origin} to {destination}",
            "request cancellation of my existing travel package before the payment deadline on {date}",
        ),
        "hard": (
            "cancel the existing reservation in {city} and explain whether the deposit can be returned under its terms",
            "withdraw the flight booking for {group} after the conference dates were moved to a later week",
            "request cancellation of the hotel order without affecting the separate airport transfer in my account",
            "cancel the car hire already arranged for {date}, provided the supplier has not yet collected the full payment",
            "close the tour reservation in {city} and send written confirmation of any refundable amount",
            "cancel the return ticket that was purchased for the wrong weekend and clarify the applicable refund process",
            "withdraw my existing booking after the event organiser confirmed that the trip will not take place",
            "request that the hotel reservation be cancelled while the refund eligibility is checked against the original terms",
        ),
    },
    "check_weather": {
        "easy": (
            "check the weather in {city} tomorrow", "find the temperature in {city} on {date}",
            "see whether it will rain in {city}", "check the weekend forecast for {city}",
            "tell me if it may snow in {city}", "find out how humid {city} will be tomorrow",
            "check the wind forecast near {city}", "see whether the afternoon will be sunny in {city}",
        ),
        "medium": (
            "check whether heavy rain is expected in {city} during our walking tour on {date}",
            "compare the expected temperatures in {city} and {city2} before we choose which stop to visit",
            "find out whether strong winds are forecast near the harbour early tomorrow morning",
            "check how humid {city} is likely to be while {group} are outdoors this weekend",
            "see whether the forecast suggests clear skies for a boat trip near {city} on {date}",
            "compare the morning and evening temperatures in {city} because our plans include an outdoor concert",
            "check how much rainfall {city} may receive during the first two days of our stay",
            "find the forecast for the mountain area near {city} before we plan a short walk",
        ),
        "hard": (
            "check whether the temperature near {city} is expected to fall below freezing after the evening performance",
            "compare the wind and rainfall forecast for {city} and {city2}, since our ferry departure depends on local conditions",
            "find out whether the afternoon forecast allows an outdoor visit to the gardens without relying on a weather warning",
            "check whether showers are expected along the coast later on {date}, although the sky is clear at present",
            "check how warm {city} is forecast to remain after sunset and around midnight",
            "check whether fog is likely near the airport before our early-morning sightseeing plans begin",
            "compare the expected rainfall by hour so we can decide when to walk between the museums in {city}",
            "find the latest local forecast for the valley, including the expected temperature and wind speed on {date}",
        ),
    },
    "get_directions": {
        "easy": (
            "show me the route from {origin} to {destination}", "give me directions to the museum in {city}",
            "find the way to the station in {city}", "tell me how to reach the airport in {city}",
            "show the walking route to the old town", "find the quickest route across {city}",
            "give directions from the hotel to the beach", "tell me how far the bus station is from the centre",
        ),
        "medium": (
            "show the step-free route from the station to the gallery in {city}",
            "find the quickest public transport connection from {origin} to {destination} after 6 p.m.",
            "explain how {group} can reach the clinic without using the stairs at the metro station",
            "compare the walking time and bus route between the hotel and the harbour in {city}",
            "give directions to the conference centre because the northern entrance is closed for repairs",
            "find an accessible route from the airport to the hotel for our arrival on {date}",
            "show the safest way to reach the riverside museum while avoiding the construction area",
            "estimate how long it takes to travel from the university to the library by tram",
        ),
        "hard": (
            "find a route from {origin} to {destination} that avoids the bridge if roadworks continue after {date}",
            "compare the flatter walking route and the bus connection for a visitor who cannot manage steep steps",
            "explain which entrance to use at the museum after the main gate was closed for maintenance",
            "show how to reach the ferry terminal from the hotel while allowing time for a transfer at the central station",
            "identify the quickest route to the clinic, provided the riverside path is open when we arrive",
            "estimate the journey time from {origin} to {destination} if we travel by local bus during the evening rush",
            "give step-by-step directions to the old town that do not require crossing the busy market square",
            "compare two public transport routes to the airport and explain where {group} should change lines",
        ),
    },
    "rent_car": {
        "easy": (
            "rent a {vehicle} in {city}", "hire a car near the airport in {city}",
            "book a scooter for {duration}", "find an automatic car for {date}",
            "rent a van for {group}", "hire a small electric car in {city}",
            "reserve a motorbike until {date}", "find a family-sized vehicle in {city}",
        ),
        "medium": (
            "arrange a {vehicle} in {city} for {group} from {date} for {duration}",
            "compare rental prices for an automatic car with unlimited mileage in {city}",
            "find a vehicle with enough luggage space for {group} and three suitcases",
            "rent a car near the station and return it at the airport in {city}",
            "book a hybrid vehicle with a child seat for collection on {date}",
            "check whether a scooter can be collected after 9 p.m. in {city}",
            "compare a compact car and a minivan for a {duration} trip around {city}",
            "arrange a rental vehicle with roadside assistance for the mountain journey",
        ),
        "hard": (
            "reserve a {vehicle} in {city} that can be collected after our train arrives on {date}",
            "compare the total rental cost for {group}, including mileage limits, insurance excess and an additional driver",
            "arrange an airport collection and city-centre return, provided the supplier permits a one-way rental",
            "find a vehicle suitable for narrow mountain roads without sacrificing space for our luggage",
            "book a rental car for {duration} and confirm that the child seat will be fitted before collection",
            "identify a four-wheel-drive option in {city} in case the rural route becomes difficult after heavy rain",
            "check whether the rental desk can hold an automatic vehicle if our flight reaches {city} later than planned",
            "compare the deposit and insurance conditions for a hybrid car before confirming the collection on {date}",
        ),
    },
    "travel_alert": {
        "easy": (
            "check the official travel alert for {country}", "find the latest safety advisory for {city}",
            "tell me whether the border crossing near {city} is officially closed", "check for a strike notice affecting {city}",
            "find the government warning about travel to {country}", "check whether the airport in {city} has issued a disruption notice",
            "look for an official update about the road closure near {city}", "check the current entry alert for visitors to {country}",
        ),
        "medium": (
            "summarise the official advisory for visitors to {country} after the transport union announced a strike",
            "check whether authorities have expanded the restricted area near {city} following the landslide",
            "find out if the airport closure notice affects passengers arriving in {city} on {date}",
            "verify which government update applies to travellers crossing the border near {country}",
            "check whether the consulate has issued a safety notice about demonstrations near the station in {city}",
            "confirm if visitors need to follow a new official health declaration before entering {country}",
            "summarise the latest transport disruption notice affecting ferries near {city}",
            "find the official guidance for tourists after the national park restricted access to {city}'s coastal area",
        ),
        "hard": (
            "verify whether the foreign ministry has revised its advisory for the northern district of {country}",
            "check if the evacuation notice now includes the ferry terminal after officials extended the coastal restriction",
            "summarise the current government warning about security incidents near the route used by visitors to {city}",
            "confirm whether the announced strike is expected to disrupt international arrivals on {date}",
            "find out which official notice applies if the border authority keeps the eastern crossing closed overnight",
            "check whether the temporary entry regulation is a formal government update rather than a general weather forecast",
            "review the latest safety bulletin before {group} travel through the area restricted by local authorities",
            "explain which districts are covered by the revised advisory and whether officials recommend postponing non-essential travel",
        ),
    },
    "check_visa": {
        "easy": (
            "check whether {nationality} needs a tourist visa for {country}",
            "find the visa requirements for a short visit to {country}",
            "tell me which documents are needed for a visitor visa to {country}",
            "check how long a visitor may stay in {country} without a visa",
            "find out whether a transit visa is needed in {country}",
            "check the passport validity rules for entering {country}",
            "tell me where to apply for a tourist visa to {country}",
            "check whether an online visa application is available for {country}",
        ),
        "medium": (
            "confirm whether {nationality} needs a short-stay visa for a {duration} holiday in {country}",
            "check which supporting documents are required because I plan to attend a conference in {country}",
            "clarify whether an airside passenger needs a transit visa during a long connection in {country}",
            "find the current entry permit rules for a family visiting {country} for the first time",
            "check how the visa application process works for a student visiting {country} for {duration}",
            "confirm whether my passport must remain valid for a certain period after leaving {country}",
            "find out which visa category applies to a short business meeting in {country}",
            "check whether a child travelling with one parent needs additional visa documents for {country}",
        ),
        "hard": (
            "determine whether {nationality} qualifies for visa-free entry to {country} if the visit lasts only {duration}",
            "verify which visa category applies to my planned conference attendance and what evidence the application requires",
            "check whether a transit permit is necessary when the connection in {country} involves changing airports",
            "clarify how the entry requirements differ for a passport holder whose visit includes study and tourism",
            "find the official process for checking a pending visa application before departure on {date}",
            "confirm whether the passport expiry date could prevent entry even though the visitor visa remains valid",
            "establish which documents {nationality} should prepare for a family visit to {country} during {duration}",
            "check if a traveller needs separate permission to enter {country} after remaining in the international transit area overnight",
        ),
    },
    "plan_trip": {
        "easy": (
            "plan a {duration} trip to {city}", "make a weekend itinerary for {city}",
            "suggest activities for a family holiday in {country}", "help me plan a short visit to {city}",
            "create a three-day travel plan for {city}", "suggest places to see in {city}",
            "plan a relaxing break in {country}", "make a simple sightseeing schedule for {city}",
        ),
        "medium": (
            "create a balanced {duration} itinerary for {city} that includes {activity}",
            "plan four days in {country} for {group} while keeping the daily schedule relaxed",
            "suggest how to divide our time between museums, food markets and parks in {city}",
            "build a family itinerary for {city} because we prefer short walks and early evenings",
            "organise a week-long visit to {country} around local culture and outdoor activities",
            "prepare a travel schedule for {city} that leaves free time after each morning activity",
            "recommend an order for visiting the main attractions in {city} over {duration}",
            "plan a low-cost holiday in {country} with a mix of cultural visits and quiet afternoons",
        ),
        "hard": (
            "design a {duration} itinerary for {city} that balances {activity} with enough time for unplanned breaks",
            "structure our visit to {country} so that {group} can see cultural sites without changing accommodation each night",
            "organise sightseeing for a Friday arrival and a Monday afternoon departure without making the schedule feel rushed",
            "prepare an itinerary that prioritises accessible attractions while avoiding an overly demanding pace",
            "compare two ways to divide a week between {city} and nearby towns, taking seasonal activities into account",
            "plan each day around one main attraction, provided the remaining time is reserved for local food and rest",
            "create a flexible schedule for {group} that includes {activity} and allows changes if the weather shifts",
            "recommend how to organise a first visit to {country} when our interests include history, nature and local cuisine",
        ),
    },
    "check_baggage": {
        "easy": (
            "check the carry-on weight limit for my flight to {city} on {date}",
            "find the checked baggage allowance for {airline} on a trip to {country}",
            "tell me the cabin bag size limit for my flight to {destination}",
            "check whether a small backpack counts as hand luggage on the flight from {origin}",
            "find out how many suitcases {group} can check on the journey to {city}",
            "check the fee for an extra suitcase on a flight to {country}",
            "tell me if a laptop bag is allowed in the cabin for travel on {date}",
            "check the baggage rules for a musical instrument on the route to {destination}",
        ),
        "medium": (
            "confirm the weight and size limits for one checked suitcase on {airline}",
            "check whether {baggage_item} can be carried in the cabin or must be checked in",
            "find out how much an additional checked bag would cost for the journey to {city}",
            "clarify whether the cabin allowance includes both a small suitcase and a personal item",
            "check the baggage dimensions that apply to the ticket for our flight on {date}",
            "confirm whether sports equipment is included in the standard checked allowance",
            "find the liquid restrictions for hand luggage before we travel through {city}",
            "check if the carrier permits a second cabin bag for {group} travelling together",
        ),
        "hard": (
            "compare the cabin and checked baggage limits for {airline}, including the permitted dimensions of each item",
            "confirm the baggage policy for a connection through {city} where another carrier operates the onward flight",
            "check whether {baggage_item} can be accepted as cabin luggage when it exceeds the usual hand-bag dimensions",
            "clarify the excess-weight fee for {group} before we decide whether to divide the luggage between two suitcases",
            "find out whether a child travelling with {group} receives a separate cabin baggage allowance",
            "verify if the ticket to {destination} permits one checked bag and a personal item on a connecting journey",
            "check what baggage allowance {airline} applies if the aircraft changes before departure on {date}",
            "explain the handling rules for {baggage_item} before our flight to {country} without changing the reservation",
        ),
    },
    "modify_booking": {
        "easy": (
            "change the date on my existing flight booking to {date}", "update the name on my hotel reservation in {city}",
            "move my current car rental to {date}", "change the room type in my existing hotel booking in {city} for {date}",
            "update the departure time on my current ticket to {date}", "add a passenger to my existing reservation for {group}",
            "change the pickup time on my car hire booking in {city}", "move my existing tour reservation in {city} to {date}",
        ),
        "medium": (
            "change the travel date on my existing flight booking to {date} without cancelling the ticket",
            "update the room category in our current hotel reservation because one more guest is joining us",
            "modify the pickup location on the car rental already booked in {city}",
            "change the passenger details on my existing ticket while keeping the same departure route",
            "move our current hotel reservation from {date} to the following weekend",
            "add a second driver to the car hire booking that is already confirmed for {duration}",
            "update the arrival time attached to my existing airport transfer reservation",
            "change the date of the tour booking already held for {group} in {city}",
        ),
        "hard": (
            "modify the existing flight reservation to a later departure while preserving the current destination and passenger names",
            "change the room type on our confirmed hotel booking without altering the dates or removing the breakfast option",
            "update the collection time on the car rental already in my account if the train reaches {city} after midnight",
            "amend the passenger information on the current booking while retaining the same seat selections",
            "move the existing reservation to {date}, provided the supplier can keep the original fare conditions",
            "change the return date on the confirmed ticket and explain any fare difference before applying the amendment",
            "add an accessibility request to the current hotel reservation without creating a second booking",
            "revise the pickup location on our existing rental agreement while keeping the return point unchanged",
        ),
    },
    "out_of_scope": {
        "easy": (
            "translate a short paragraph about {topic} into {language}",
            "explain how {topic} works", "solve this basic algebra problem",
            "write a birthday message for my colleague", "suggest a recipe using fresh vegetables",
            "check the grammar in my work email", "summarise a chapter about {topic}",
            "help me organise a weekly study timetable",
        ),
        "medium": (
            "explain the main causes of {topic} in language suitable for a school presentation",
            "review this Python function and help me fix the error in its calculation",
            "compare two methods for saving money while I prepare a household budget",
            "write a polite email asking my manager to move our project deadline",
            "translate the instructions for a laboratory activity into {language}",
            "suggest a balanced meal plan for a busy working week",
            "summarise the key arguments in an article about {topic}",
            "help me create a spreadsheet formula that calculates monthly expenses",
        ),
        "hard": (
            "explain how research into {topic} could influence public policy and everyday decision-making",
            "review Python code that processes {topic} data and identify why its database query returns duplicated rows",
            "compare two approaches to teaching {topic} in secondary schools, including their long-term advantages and drawbacks",
            "prepare a concise presentation about {topic} for colleagues who have limited background knowledge",
            "estimate missing values in a spreadsheet with {amount} monthly records responsibly",
            "translate a formal university email into {language} while preserving its respectful tone and main purpose",
            "explain how regular deposits of {amount} might affect a savings balance when interest is added each month",
            "help me revise an essay about {topic} so that its main argument is easier to follow",
        ),
    },
}

CONTEXTS = {
    "book_flight": ("our departure date is flexible by one day", "one passenger needs extra time to change terminals", "we are travelling during a busy school holiday", "the meeting in {origin} may finish later than planned"),
    "book_hotel": ("our arrival may be after midnight", "one guest needs step-free access", "the conference venue is outside the centre", "our family would prefer adjoining rooms"),
    "cancel_order": ("the event has been postponed", "our travel plans have changed unexpectedly", "the supplier has not confirmed the final details", "the booking was made for the wrong weekend"),
    "check_weather": ("our walking tour starts early", "we plan to spend the afternoon outdoors", "the ferry leaves before sunrise", "the group includes several older visitors"),
    "get_directions": ("the main entrance is closed for repairs", "we are travelling with a wheelchair user", "the appointment finishes after the evening rush begins", "the route beside the river is under construction"),
    "rent_car": ("we need room for three suitcases", "our train arrives after the rental desk closes", "the trip includes narrow rural roads", "two people in the group may drive"),
    "travel_alert": ("officials have announced a disruption near the crossing", "the transport union has planned a strike", "the local authority has restricted access to the coast", "the foreign ministry revised its advisory"),
    "check_visa": ("my passport was issued in {country2}", "the visit will include a short business meeting", "the connection requires an overnight stop", "a child will travel with only one parent"),
    "plan_trip": ("we have only four days in the region", "the group enjoys both museums and nature", "our budget is limited to {budget}", "we prefer a relaxed pace with free afternoons"),
    "check_baggage": ("my ticket includes one checked suitcase", "the connecting flight uses a different carrier", "we need to carry fragile equipment", "the group is travelling with a young child"),
    "modify_booking": ("my existing reservation still shows the original dates", "one more passenger has joined the group", "the train arrival time has changed", "the hotel has offered a different room category"),
    "out_of_scope": ("I am preparing a presentation about {topic}", "my spreadsheet contains several missing values", "the code runs but returns an incorrect result", "I need to improve the tone of a work email"),
}

CONDITIONS = {
    "book_flight": ("the airline changes the departure time again", "the airline change the departure time again", "the route to become unavailable", "the carrier moved our connection without notice", "the airline confirms the revised departure time"),
    "book_hotel": ("the property moves our room to another floor", "the property move our room to another floor", "the accessible suite to become unavailable", "the hotel recorded the wrong arrival date", "the property confirms the room category"),
    "cancel_order": ("the supplier keeps the payment after cancellation", "the supplier keep the payment after cancellation", "the event to be postponed again", "another passenger paid for the booking", "the supplier confirms the cancellation terms"),
    "check_weather": ("the temperature drops sharply after sunset", "the temperature drop sharply after sunset", "the wind speed to increase before the ferry leaves", "the forecast changed since yesterday morning", "the local forecast confirms the expected conditions"),
    "get_directions": ("the bridge closes before we reach it", "the bridge close before we reach it", "the river path to remain under repair", "the bus route changed after the timetable was issued", "the local authority confirms which entrance is open"),
    "rent_car": ("the collection desk closes before our train arrives", "the collection desk close before our train arrives", "the rural road to become difficult after heavy rain", "the supplier changed the pickup location without notice", "the rental company confirms the collection point"),
    "travel_alert": ("the authorities extend the restricted area", "the border crossing be closed overnight", "the strike to affect international services", "the ministry revised its advisory earlier that morning", "officials confirm the current safety notice"),
    "check_visa": ("the entry rules change before departure", "the entry rules change before departure", "the passport to expire before the return journey", "the consulate amended the document list", "the immigration office confirms the current requirements"),
    "plan_trip": ("we need to shorten the holiday by one day", "we need to shorten the holiday by one day", "the group to prefer indoor activities", "our schedule became busier than expected", "the group confirms its preferred pace"),
    "check_baggage": ("the carrier changes the cabin size limit", "the carrier change the cabin size limit", "the fragile item to require special handling", "the ticket been issued under a different fare type", "the airline confirms which allowance applies"),
    "modify_booking": ("the existing reservation cannot be changed online", "the booking website fail to update the passenger details", "the hotel to move our booking to another room", "the hotel moved our booking to another room", "the supplier confirms the revised booking details"),
    "out_of_scope": ("the spreadsheet contains duplicate rows", "the spreadsheet contain duplicate rows", "the code to return an error after deployment", "the report used outdated figures", "the finance team confirms the final figures"),
}

EASY_FRAMES = (
    "Could you {action}?", "Please {action}.", "I need to {action}.",
    "I'd like to {action}.", "Can you help me {action}?", "Would you {action}?",
    "I want to {action}.", "Could I ask you to {action}?",
)
MEDIUM_FRAMES = (
    "Because {context}, could you {action}?",
    "Given that {context}, would you please {action}?",
    "Although {context}, I was wondering if you could {action}.",
    "Since {context}, could you {action} for us?",
    "In light of the fact that {context}, would you {action}?",
    "As {context}, please {action}.",
    "While {context}, could you also {action}?",
    "Our situation has changed because {context}; could you {action}?",
)
HARD_FRAMES = (
    "If {if_condition}, could you {action}?",
    "Should {should_condition}, would you be able to {action}?",
    "Were {were_condition}, might you {action}?",
    "Had {had_condition}, could you {action} before we proceed?",
    "Although {context}, I would be grateful if you could {action}.",
    "Not until {confirmation} should we {action}.",
    "Only after {confirmation} would I ask you to {action}.",
    "Even if {if_condition}, it would help if you could {action}.",
)


def normalize(sentence):
    sentence = unicodedata.normalize("NFKC", sentence).lower()
    return " ".join(re.findall(r"[a-z0-9']+", sentence))


def load_rows(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def allocate(total):
    base, remainder = divmod(total, 3)
    return {"easy": base + (remainder > 0), "medium": base + (remainder > 1), "hard": base}


def make_slots(rng):
    origin, destination = rng.sample(CITIES, 2)
    country, country2 = rng.sample(COUNTRIES, 2)
    return {
        "city": rng.choice(CITIES), "city2": rng.choice(CITIES),
        "origin": origin, "destination": destination,
        "country": country, "country2": country2,
        "date": rng.choice(DATES), "duration": rng.choice(DURATIONS),
        "group": rng.choice(GROUPS), "nationality": rng.choice(NATIONALITIES),
        "activity": rng.choice(ACTIVITIES), "vehicle": rng.choice(VEHICLES),
        "airline": rng.choice(("my airline", "the carrier", "the airline shown on my ticket", "the operating airline")),
        "baggage_item": rng.choice(("a musical instrument", "a folded pushchair", "a small camera tripod", "fragile sports equipment", "a large cabin suitcase", "a box of medical supplies")),
        "budget": rng.choice(("£600", "€800", "$1,200", "a modest budget", "the amount already approved", "£950")),
        "amount": rng.choice(("£50", "€75", "$120", "£300", "€1,000", "$2,500", "£125", "€400")),
        "topic": rng.choice(TOPICS), "language": rng.choice(LANGUAGES),
    }


def make_sentence(intent, level, rng):
    slots = make_slots(rng)
    action = rng.choice(ACTIONS[intent][level]).format(**slots)
    if level == "easy":
        return rng.choice(EASY_FRAMES).format(action=action)
    context = rng.choice(CONTEXTS[intent]).format(**slots)
    if level == "medium":
        return rng.choice(MEDIUM_FRAMES).format(context=context, action=action)
    if_condition, should_condition, were_condition, had_condition, confirmation = CONDITIONS[intent]
    return rng.choice(HARD_FRAMES).format(
        action=action,
        context=context,
        if_condition=if_condition.format(**slots),
        should_condition=should_condition.format(**slots),
        were_condition=were_condition.format(**slots),
        had_condition=had_condition.format(**slots),
        confirmation=confirmation.format(**slots),
    )


def generate_additions(rows):
    counts = Counter(row["intent"] for row in rows)
    unknown = set(counts) - set(INTENTS)
    if unknown:
        raise ValueError(f"Unexpected existing labels: {sorted(unknown)}")
    over_target = {label: count for label, count in counts.items() if count > TARGET_PER_LABEL}
    if over_target:
        raise ValueError(f"Some labels already exceed the per-label target: {over_target}")

    used = {normalize(row["sentence"]) for row in rows}
    if "" in used:
        raise ValueError("Canonical CSV contains an empty sentence.")
    rng = random.Random(SEED)
    additions = []
    generation_report = {}

    for intent in INTENTS:
        needed = TARGET_PER_LABEL - counts[intent]
        level_counts = allocate(needed)
        generation_report[intent] = {"old": counts[intent], "new": needed, **level_counts}
        for level, target in level_counts.items():
            made = 0
            attempts = 0
            max_attempts = max(20000, target * 500)
            while made < target and attempts < max_attempts:
                attempts += 1
                sentence = re.sub(r"\s+([?.!,;:])", r"\1", make_sentence(intent, level, rng)).strip()
                sentence = re.sub(r"\s+", " ", sentence)
                key = normalize(sentence)
                words = len(sentence.split())
                if not key or key in used or words < 4 or words > 42:
                    continue
                used.add(key)
                additions.append({"sentence": sentence, "intent": intent, "difficulty": level})
                made += 1
            if made != target:
                raise RuntimeError(f"Could generate only {made}/{target} {level} examples for {intent}.")

    return additions, generation_report


def validate(rows, additions):
    if not rows or list(rows[0]) != ["sentence", "intent"]:
        raise ValueError("Canonical CSV schema must remain sentence,intent.")
    if not additions:
        raise ValueError("No staged additions were generated.")
    staged_counts = Counter(row["intent"] for row in additions)
    staged_levels = Counter(row["difficulty"] for row in additions)
    all_norms = [normalize(row["sentence"]) for row in rows + additions]
    duplicate_count = len(all_norms) - len(set(all_norms))
    if duplicate_count:
        raise ValueError(f"Found {duplicate_count} duplicate or normalized duplicate sentences.")
    totals = Counter(row["intent"] for row in rows + additions)
    if set(totals) != set(INTENTS) or any(totals[label] != TARGET_PER_LABEL for label in INTENTS):
        raise ValueError(f"Final label totals do not match target: {dict(totals)}")
    if any(not row["sentence"].isascii() for row in additions):
        raise ValueError("Generated text contains unexpected non-ASCII characters.")
    return staged_counts, staged_levels, totals


def write_staging(additions):
    STAGING_PATH.parent.mkdir(parents=True, exist_ok=True)
    with STAGING_PATH.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=("sentence", "intent", "difficulty"))
        writer.writeheader()
        writer.writerows(additions)


def create_stage():
    rows = load_rows(DATA_PATH)
    additions, report = generate_additions(rows)
    staged_counts, levels, totals = validate(rows, additions)
    write_staging(additions)
    print(f"Base rows: {len(rows)}")
    print(f"Staged rows: {len(additions)}")
    print(f"Final rows: {len(rows) + len(additions)}")
    print("Difficulty counts:", dict(levels))
    print("Final per-label counts:", dict(sorted(totals.items())))
    print("Per-label additions and difficulty:")
    for label in INTENTS:
        print(f"  {label}: {report[label]}")
    print("Staging file:", STAGING_PATH)
    print("No dataset merge has been performed yet.")


def merge_stage():
    rows = load_rows(DATA_PATH)
    staged = load_rows(STAGING_PATH)
    if not staged or list(staged[0]) != ["sentence", "intent", "difficulty"]:
        raise ValueError("Staging CSV schema must be sentence,intent,difficulty.")
    additions = [{"sentence": row["sentence"], "intent": row["intent"], "difficulty": row["difficulty"]} for row in staged]
    _, levels, totals = validate(rows, additions)

    backup = DATA_PATH.with_name("intents_8intent.backup_before_12_labels_20261201.csv")
    if backup.exists():
        raise FileExistsError(f"Refusing to overwrite existing backup: {backup}")
    shutil.copy2(DATA_PATH, backup)

    temp_path = DATA_PATH.with_suffix(".merged.tmp")
    try:
        with temp_path.open("w", encoding="utf-8-sig", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=("sentence", "intent"))
            writer.writeheader()
            writer.writerows(rows)
            writer.writerows({"sentence": row["sentence"], "intent": row["intent"]} for row in additions)
        temp_path.replace(DATA_PATH)
    except Exception:
        if temp_path.exists():
            temp_path.unlink()
        raise

    written = load_rows(DATA_PATH)
    if len(written) != TARGET_PER_LABEL * len(INTENTS):
        raise RuntimeError("Post-merge total row count failed validation.")
    print(f"Merged {len(additions)} new rows; final total: {len(written)}")
    print("Per-label totals:", dict(sorted(totals.items())))
    print("Difficulty distribution of additions:", dict(levels))
    print("Backup:", backup)


def main():
    parser = argparse.ArgumentParser(description="Generate and optionally merge a balanced 12-label intent dataset.")
    parser.add_argument("--merge", action="store_true", help="Merge the validated staging CSV into the canonical dataset.")
    args = parser.parse_args()
    if args.merge:
        merge_stage()
    else:
        create_stage()


if __name__ == "__main__":
    main()
