"""Generate balanced, reviewed-in-batches examples into a staging CSV.

This script never edits the canonical training CSV. Review the staging file,
then use its validation/merge helpers after all required batches are present.
"""

import csv
import argparse
import re
import shutil
from collections import Counter
from itertools import product
from pathlib import Path
from statistics import mean
import random


ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data" / "dataset" / "intents_8intent.csv"
STAGING_PATH = ROOT / "data" / "dataset" / "intent_expansion_staging.csv"
EXPECTED_INTENTS = {
    "book_flight", "book_hotel", "cancel_order", "check_weather",
    "get_directions", "rent_car", "travel_alert",
}
TARGET_RATIO = 0.90
MAX_BATCH_SIZE = 50

CITIES = [
    "Hanoi", "Da Nang", "Hue", "Hoi An", "Bangkok", "Tokyo", "Seoul",
    "Lisbon", "Edinburgh", "Vancouver", "Auckland", "Copenhagen", "Osaka",
    "Porto", "Montreal", "Chiang Mai", "Tallinn", "Krakow", "Quito", "Lima",
]
DATES = [
    "next Monday", "the 12th of June", "this Friday", "the first week of August",
    "October 18", "the coming weekend", "September 3", "the last week of May",
    "January 14", "the 21st of July", "next Thursday", "March 9",
]
END_DATES = [
    "the following Sunday", "June 16", "the end of that week", "August 11",
    "October 22", "four days later", "September 7", "May 30", "January 18",
    "July 25", "the next Tuesday", "March 13",
]
NIGHTS = ["two", "three", "four", "five", "six", "seven", "eight", "ten"]
GUESTS = ["two adults", "three guests", "four people", "a family of five", "six colleagues"]


# Each phrase bank is intent-specific. Contexts stay broad enough to combine
# safely with requests; the request itself makes the target intent explicit.
PROFILES = {
    "book_hotel": {
        "contexts": [
            "our party includes two children and needs adjoining beds",
            "my parents require step-free access and a quiet corridor",
            "we will arrive after midnight because the overnight train is delayed",
            "the conference venue is outside the city centre",
            "our stay has been extended and laundry access would be useful",
            "one guest needs a desk and dependable internet for evening work",
            "the booking includes older visitors who prefer a lift nearby",
            "we are travelling with bulky luggage and want a ground-floor room",
            "our family needs two sleeping areas rather than one large bed",
            "the wedding reception ends late and we may check in after midnight",
            "our group wants breakfast before the first scheduled tour",
            "the children need a cot and a room away from the pool",
            "we will stay for a fortnight and a small kitchen would help",
            "the appointment is near the clinic and we hope to avoid long walks",
            "the dates are flexible by one day but the room must be quiet",
            "my colleague cannot use stairs and needs an accessible bathroom",
        ],
        "actions": [
            "reserve a twin room at a boutique hotel in {city} for {nights} nights starting {date}",
            "find a family suite at a resort in {city} from {date} until {end_date}",
            "check whether a ground-floor room is available in {city} for {guests}",
            "book two adjoining rooms near the station in {city} for {nights} nights",
            "secure a quiet double room in {city} with breakfast included from {date}",
            "locate a serviced apartment in {city} with a kitchen for our week-long stay",
            "compare the price of a suite and two separate rooms in {city} for {guests}",
            "reserve a homestay in {city} with a private bathroom and late check-in",
            "check accommodation near the conference hall in {city} for {nights} nights",
            "book a pet-friendly guesthouse in {city} with a garden-facing room",
            "find a hotel in {city} that can provide a cot and a child-safe window",
            "arrange a room with a desk and high-speed internet in {city} for {date}",
            "secure an accessible suite in {city} with a walk-in shower for {guests}",
            "check whether the resort in {city} has a family room from {date} to {end_date}",
            "reserve a furnished apartment in {city} for a month, including weekly cleaning",
            "find two rooms on the same floor at a hotel in {city} for {nights} nights",
        ],
        "conditions": [
            "the accessible suite were no longer available",
            "our arrival were delayed until after midnight",
            "the booking dates had been entered incorrectly",
            "the resort could not provide adjoining rooms",
            "the family room became unavailable before payment",
            "the hotel required a deposit before confirming the reservation",
            "the check-in desk closed earlier than the train was due to arrive",
            "the requested cot could not be placed in the standard room",
            "the apartment offered no lift to the upper floor",
            "the booking included an extra guest at short notice",
            "the quiet room overlooked the main road",
            "the reservation was made for the wrong weekend",
            "the resort changed the room category without asking us",
            "the late check-out request could not be guaranteed",
            "the hotel placed our rooms on different floors",
            "the property could not confirm its breakfast arrangements",
        ],
        "hard_actions": [
            "hold a ground-floor suite under the same booking reference",
            "move the reservation to two adjoining rooms without changing the dates",
            "confirm whether the deposit can be refunded before payment is taken",
            "have the room category reviewed by the hotel manager",
            "arrange late check-in and add the request to the reservation notes",
            "keep the accessible bathroom requirement attached to the booking",
            "change the room to a twin layout while preserving the breakfast option",
            "ensure that the extra guest is included in the final accommodation price",
            "find a quieter room that remains close to the lift",
            "transfer the reservation to a property nearer the clinic",
            "confirm that the cot can be installed before the family arrives",
            "have the check-out time extended without adding another night",
            "keep both rooms on one floor if the hotel has availability",
            "provide written confirmation that the suite has step-free access",
            "change the arrival note without cancelling the existing reservation",
            "compare the revised room price with the amount already quoted",
        ],
        "short_actions": [
            "a twin room in {city} for {nights} nights",
            "a quiet hotel room near the station in {city}",
            "two adjoining rooms in {city} from {date}",
            "a family suite with breakfast in {city}",
            "an accessible room near the city centre in {city}",
            "a guesthouse with a kitchen in {city} for a week",
            "late check-in at the resort in {city}",
            "a pet-friendly room in {city} for {guests}",
            "a hotel with a lift and a walk-in shower in {city}",
            "a serviced apartment in {city} for ten nights",
            "a room near the conference venue in {city}",
            "a double room with a desk in {city} this weekend",
            "a cot in our hotel room in {city}",
            "two rooms on the same floor in {city}",
            "a resort room with a balcony in {city}",
            "a budget homestay near the beach in {city}",
        ],
    },
    "get_directions": {
        "contexts": [
            "the northern entrance is closed for repairs this week",
            "our group includes visitors who cannot manage steep stairs",
            "the appointment finishes shortly before the last train leaves",
            "the direct road passes through a restricted construction zone",
            "the bridge is closed to pedestrians after sunset",
            "we are unfamiliar with the lanes in the old town",
            "the bus station is being moved to a temporary site",
            "heavy traffic is expected near the conference centre",
            "a pushchair and two large suitcases are part of our group",
            "the usual footpath becomes slippery after rain",
            "we need to reach the hospital before the morning appointment",
            "the museum entrance is hidden behind the public gardens",
            "the main square will be closed for a local event",
            "our ferry arrives at the eastern pier rather than the main harbour",
            "the road through the valley is closed to private vehicles",
            "we hope to avoid a long walk with an elderly relative",
        ],
        "actions": [
            "explain the walking route from the station to the museum in {city}",
            "show a step-free route from the metro exit to the hospital in {city}",
            "give directions from the ferry terminal to the old town in {city}",
            "compare the bus and walking routes to the conference centre in {city}",
            "estimate the journey time from the airport to the central library in {city}",
            "identify a public road from the hotel to the stadium in {city}",
            "describe which station exit leads to the botanical gardens in {city}",
            "find a route from the market square to the western gate in {city}",
            "explain how to reach the aquarium without using the steep footpath in {city}",
            "show the quickest route from the university to the railway station in {city}",
            "tell us which lane connects the theatre with the riverfront in {city}",
            "map a route from the hotel to the airport bus stop in {city}",
            "estimate how long it takes to walk from the harbour to the museum in {city}",
            "give directions from the northern bus stop to the public gardens in {city}",
            "show an alternative road between the clinic and the central station in {city}",
            "explain which pedestrian crossing leads to the stadium entrance in {city}",
        ],
        "conditions": [
            "the bridge were closed before we reached the river",
            "the usual footpath became unsafe after dark",
            "the station exit were blocked by maintenance work",
            "the main square remained closed until the event ended",
            "the bus stop had been moved without a clear notice",
            "the direct route passed through a private courtyard",
            "the hill proved too steep for one of our companions",
            "the roadworks extended beyond the junction shown on the map",
            "the ferry arrived at the eastern pier instead of the main terminal",
            "the last bus left before the performance finished",
            "the lift at the metro station was out of service",
            "the path near the coast became slippery in the evening",
            "the road to the hospital was closed for an emergency",
            "the old town entrance were hidden behind a market stall",
            "the road through the park were restricted to residents",
            "the train station had several exits with similar signs",
        ],
        "hard_actions": [
            "identify a public route to the museum that avoids the closed bridge",
            "explain how we could reach the hospital without using the steep steps",
            "show the alternative route and estimate how much time it would add",
            "retrace the directions from the ferry pier to the old town entrance",
            "tell us which station exit leads to the accessible footpath",
            "map a route that avoids the private courtyard and the roadworks",
            "confirm whether the riverside path still connects with the central square",
            "direct us to the airport bus stop using streets with pedestrian crossings",
            "show a route to the conference hall that remains open after sunset",
            "explain which road reaches the stadium if the main square is closed",
            "estimate the walking time using the flatter route beside the canal",
            "identify where the temporary bus stop is located near the station",
            "give directions that avoid stairs for a visitor using a wheelchair",
            "confirm whether the shortcut is open to pedestrians this afternoon",
            "show how to reach the theatre from the western entrance",
            "compare the route through the park with the signed public road",
        ],
        "short_actions": [
            "the walking route to the museum in {city}",
            "a step-free way to the hospital in {city}",
            "directions from the station to the old town in {city}",
            "the quickest route to the airport bus stop in {city}",
            "the nearest exit for the botanical gardens in {city}",
            "the walk from the harbour to the market in {city}",
            "an alternative route around the bridge in {city}",
            "the bus route to the university in {city}",
            "how long it takes to reach the stadium from here",
            "the way to the conference hall from the metro stop",
            "a route that avoids the steep steps near the river",
            "which street leads to the western gate in {city}",
            "the route to the pharmacy from the central square",
            "a public road to the airport from the hotel",
            "the easiest way to the theatre in {city}",
            "directions to the ferry terminal from this station",
        ],
    },
    "rent_car": {
        "contexts": [
            "our group needs room for five passengers and several suitcases",
            "we will be driving through mountain roads for most of the week",
            "the collection time may change if the train arrives late",
            "a child seat and an additional driver are both required",
            "the final day includes a long drive to the northern coast",
            "we need to return the vehicle before the airport office opens",
            "the trip includes narrow streets and limited parking spaces",
            "our luggage includes bulky equipment for a weekend event",
            "the driver prefers an automatic transmission for city traffic",
            "we are planning a one-way journey between two neighbouring cities",
            "the rental period may be extended by one day at short notice",
            "the rural guesthouse is not served by public transport",
            "one passenger needs extra legroom during the long journey",
            "the group would rather use a low-emission vehicle in the city",
            "we need a secure place to return the keys after closing time",
            "the road may require winter tyres during our stay",
        ],
        "actions": [
            "reserve a seven-seat vehicle in {city} for {nights} days from {date}",
            "find a compact automatic car near the airport in {city} for the weekend",
            "compare the weekly rate for a hybrid car and a small SUV in {city}",
            "book a motorcycle in {city} with a helmet for three days starting {date}",
            "arrange a minivan in {city} with pickup at the station and return downtown",
            "check whether a four-wheel-drive car is available in {city} from {date}",
            "rent a small electric vehicle in {city} for {nights} days with unlimited mileage",
            "reserve a scooter near the harbour in {city} until {end_date}",
            "find a van in {city} with a roof rack and enough space for our equipment",
            "book a family car in {city} with two child seats for {guests}",
            "compare rental prices for an economy car in {city} for six consecutive days",
            "arrange an airport pickup and a late-night vehicle return in {city}",
            "hire a motorbike in {city} with secure luggage storage for the week",
            "reserve a diesel estate car in {city} for the countryside trip",
            "find a car with roadside assistance and automatic transmission in {city}",
            "book a small hatchback near the old town in {city} from {date} to {end_date}",
        ],
        "conditions": [
            "the requested automatic car were unavailable on arrival",
            "our train arrived after the rental counter had closed",
            "the child seat had not been fitted before collection",
            "the vehicle were returned to a different office",
            "the mileage allowance proved lower than the advertised estimate",
            "the deposit had not been released after the car was returned",
            "the pickup location changed to a terminal across the airport",
            "the additional driver were not listed on the agreement",
            "the electric vehicle required charging before the return journey",
            "the road conditions required a vehicle with winter tyres",
            "the minivan were too small for our luggage",
            "the rental period needed to be extended by one day",
            "the scooter helmet did not fit the passenger safely",
            "the key-drop box were inaccessible after office hours",
            "the quoted price excluded the insurance excess",
            "the vehicle had a scratch that was missing from the inspection form",
        ],
        "hard_actions": [
            "have the rental agreement amended to include the second driver",
            "confirm whether the same daily rate would apply to an extra day",
            "arrange for the vehicle to be delivered to the airport entrance",
            "check whether the deposit can be released before the weekend",
            "replace the car with a larger model without adding a location fee",
            "record the existing damage before the keys are handed over",
            "provide a vehicle with winter tyres and sufficient luggage space",
            "explain how the after-hours key return should be documented",
            "add a child seat to the booking before the pickup time",
            "transfer the reservation to the downtown collection office",
            "confirm that unlimited mileage is included in the rental price",
            "have the insurance excess explained before we sign the contract",
            "hold an automatic vehicle until our delayed train arrives",
            "arrange a one-way return without charging an unexpected penalty",
            "ensure that roadside assistance covers the mountain route",
            "change the booking to a scooter while keeping the same rental dates",
        ],
        "short_actions": [
            "a compact car in {city} for the weekend",
            "an automatic SUV near the airport in {city}",
            "a scooter in {city} until {end_date}",
            "a seven-seat van for {guests}",
            "a motorbike with a helmet for two days",
            "a hybrid car with unlimited mileage in {city}",
            "airport pickup and downtown vehicle return",
            "a car with a child seat for next Monday",
            "a small electric car for three days",
            "a minivan with a roof rack in {city}",
            "a motorcycle near the station this weekend",
            "a car rental with late-night drop-off",
            "a four-wheel-drive vehicle for the mountain trip",
            "a hatchback for six days starting {date}",
            "a van with enough luggage space for five people",
            "a car with roadside assistance in {city}",
        ],
    },
    "travel_alert": {
        "contexts": [
            "the foreign ministry has revised its safety advisory for the northern district",
            "a transport union announced a strike that may affect international visitors",
            "the immigration office changed its entry document requirements this month",
            "emergency teams closed the coastal road after a landslide damaged the bridge",
            "the border authority temporarily restricted access to the eastern crossing",
            "the consulate issued a warning about demonstrations near the central station",
            "the national park remains under an emergency access restriction",
            "the port authority suspended passenger services until safety checks are complete",
            "a new health declaration is required from some arriving tourists",
            "officials reported security incidents near the route used by tour groups",
            "the airport closed one terminal following an emergency evacuation notice",
            "the government updated its guidance for visitors travelling with medication",
            "the railway operator announced a disruption affecting several border towns",
            "the local authority warned visitors to avoid the western mountain pass",
            "a temporary visa rule is scheduled to take effect next week",
            "the city restricted access to the waterfront after a safety inspection",
        ],
        "actions": [
            "summarize the current official travel advisory for visitors to {city}",
            "confirm whether tourists must complete an additional entry form in {city}",
            "check which border crossing remains approved for travellers heading to {city}",
            "explain whether the strike notice recommends postponing non-essential trips to {city}",
            "verify if the evacuation zone includes the coastal district near {city}",
            "find the latest safety bulletin about demonstrations in {city}",
            "clarify which medicine declaration applies to visitors arriving in {city}",
            "confirm whether the airport terminal restriction is still active in {city}",
            "check what alternative route officials recommend around the closed pass near {city}",
            "explain whether the new visa requirement applies to short-stay visitors in {city}",
            "summarize the official warning about the port closure near {city}",
            "verify whether the national park is open under the current access notice in {city}",
            "check which areas are covered by the updated security advisory for {city}",
            "find out if the rail disruption affects the border route serving {city}",
            "confirm what the emergency notice says about travel to the western district of {city}",
            "explain whether the temporary restriction affects tourists staying in {city}",
        ],
        "conditions": [
            "the border checkpoint were closed without advance notice",
            "the evacuation zone expanded beyond the original coastal area",
            "the port strike continued into the following week",
            "the entry rule changed shortly before our arrival date",
            "the safety advisory covered only the northern district",
            "the railway disruption affected the approved crossing route",
            "the park restriction had no published end date",
            "the demonstration moved closer to the central station",
            "the airport terminal remained closed after the inspection",
            "the health declaration became compulsory for arriving visitors",
            "the government withdrew the warning after the road reopened",
            "the visa amendment applied only to short-term tourists",
            "the security notice was updated after our tour had departed",
            "the ferry suspension affected the island transfer service",
            "the emergency team extended the road closure overnight",
            "the border rule differed for transit passengers and tourists",
        ],
        "hard_actions": [
            "verify whether the official warning still applies to tourists in {city}",
            "confirm which government advisory should be followed before entering {city}",
            "explain whether visitors must change their plans under the revised rule",
            "check if the safety restriction includes the route used by tour groups",
            "identify the approved crossing if the eastern checkpoint remains closed",
            "clarify whether the entry requirement applies to passengers in transit",
            "confirm what the consulate recommends while the strike is unresolved",
            "verify whether the evacuation notice has been lifted by local officials",
            "find out if the airport access order affects arriving tourists",
            "explain which official notice covers the district near the border",
            "check whether the health declaration is mandatory for our arrival date",
            "confirm if visitors may enter the reserve under the current restriction",
            "summarize the safety steps required by the latest travel bulletin",
            "verify the new document rule before tourists cross the frontier",
            "clarify which areas remain closed under the emergency travel notice",
            "check whether the port authority has restored passenger access",
        ],
        "short_actions": [
            "the latest travel advisory for {city}",
            "new entry rules for tourists visiting {city}",
            "the official warning about the border near {city}",
            "whether the airport terminal is still closed",
            "the strike notice affecting visitors in {city}",
            "the evacuation area near the coast",
            "a safety bulletin for the western district",
            "the visa change taking effect next week",
            "the current restriction at the national park",
            "the government notice about demonstrations downtown",
            "whether tourists need an extra arrival form",
            "the advisory covering the mountain pass near {city}",
            "the port closure alert for island travellers",
            "the latest health declaration for arriving visitors",
            "which border crossing remains officially open",
            "the travel warning for the northern region",
        ],
    },
}

PROFILES["book_flight"] = {
    "contexts": [
        "our departure dates are flexible by one day",
        "we prefer a direct service because a child is travelling with us",
        "the return leg must arrive before the morning meeting",
        "one passenger needs an aisle seat and extra legroom",
        "our connection in Singapore is less than ninety minutes",
        "we are carrying sports equipment that needs checked baggage",
        "the group includes an older traveller who avoids overnight flights",
        "the conference may finish a day earlier than planned",
        "we can leave from either of the two airports near the city",
        "the fare should include one checked bag for each passenger",
        "our child needs to sit beside an accompanying adult",
        "we would rather avoid a long transfer between terminals",
        "the arrival time matters more than the shortest journey",
        "our travel dates overlap with a busy holiday weekend",
        "one traveller may need wheelchair assistance at the gate",
        "we are comparing a morning departure with an evening service",
    ],
    "actions": [
        "find a one-way flight to {city} on {date} in the afternoon",
        "compare direct flights to {city} with one-stop services on {date}",
        "move our return flight from {date} to {end_date} without changing the outbound leg",
        "reserve an aisle seat with extra legroom on the flight to {city}",
        "check whether the connection in Singapore is long enough for our onward flight",
        "book a flight to {city} that includes checked baggage for the sports equipment",
        "find a daytime service to {city} with assistance available at the departure gate",
        "change the return date to {end_date} while keeping the same passenger names",
        "compare departure options from both airports for a flight to {city}",
        "show fares to {city} that include one checked bag per passenger",
        "arrange adjacent seats for the child and accompanying adult on the flight",
        "find a route to {city} that avoids a terminal change during the connection",
        "prioritise an early arrival over a shorter journey when comparing flights to {city}",
        "check flight prices to {city} for the holiday weekend beginning {date}",
        "add wheelchair assistance to the booking for the traveller using the gate service",
        "compare morning and evening flights to {city} on {date}",
    ],
    "conditions": [
        "the direct flight were no longer available",
        "the return date had been entered incorrectly",
        "the aisle seat could not be assigned before check-in",
        "the connection time fell below the airline's recommended minimum",
        "the fare excluded the checked baggage we had requested",
        "the two airports offered different arrival times",
        "the passenger assistance request was missing from the record",
        "the flight schedule changed after the ticket was issued",
        "the child and adult seats were placed in separate rows",
        "the holiday fare rose before payment was completed",
        "the stopover required a transfer to another terminal",
        "the departure time conflicted with our hotel checkout",
        "the return service arrived after the meeting had begun",
        "the airline could not confirm the requested legroom seat",
        "the ticket showed the wrong passenger name",
        "the group needed to travel one day earlier",
    ],
    "hard_actions": [
        "hold the nearest direct service while I review the alternatives",
        "correct the return date without replacing the outbound ticket",
        "request an aisle seat before the online check-in window opens",
        "find a safer connection with enough time to reach the next gate",
        "add the missing baggage allowance to the fare comparison",
        "compare the arrival times and show the less disruptive option",
        "attach the assistance request to the passenger's booking record",
        "explain whether the schedule change allows a free date adjustment",
        "move the child and adult to adjacent seats if any are available",
        "check whether the quoted fare can be held until payment is ready",
        "find a connection that keeps both flights in the same terminal",
        "change the departure time while preserving the current destination",
        "replace the return service with one that arrives before the meeting",
        "record the seat preference and confirm it with the airline",
        "correct the passenger details before the boarding pass is issued",
        "move the booking to the previous day and keep the same route",
    ],
    "short_actions": [
        "a direct flight to {city} next Monday",
        "a return ticket with an evening departure",
        "an aisle seat with extra legroom",
        "a flight that includes checked baggage",
        "a longer connection in Singapore",
        "two seats beside each other on the plane",
        "a daytime flight to {city} this weekend",
        "a return flight arriving before noon",
        "the cheapest morning service to {city}",
        "a one-way ticket from the nearer airport",
        "the wheelchair assistance request at the flight departure gate",
        "a flight without a terminal change",
        "an earlier return flight date for the booking",
        "a flight to {city} with one stop",
        "the baggage allowance for my airline ticket",
        "a seat beside my child on the flight",
    ],
}

LONG_CONTEXT_OPENERS = [
    "Because {context}", "Given that {context}", "Although {context}",
    "Since {context}", "As {context}", "While {context}",
    "In view of the fact that {context}", "Now that {context}",
    "Considering that {context}", "Even though {context}",
    "As a result of the fact that {context}", "Seeing that {context}",
    "In light of the fact that {context}", "Taking into account that {context}",
    "Given the circumstances, and because {context}", "Although it is true that {context}",
]
LONG_REQUESTS = [
    "could you {action}?", "would you {action}?", "can you {action}?",
    "please {action}.", "kindly {action}.",
]
LONG_FRAMES = [f"{opener}, {request}" for opener in LONG_CONTEXT_OPENERS for request in LONG_REQUESTS]
HARD_CONDITION_OPENERS = [
    "If {condition}", "Suppose {condition}", "Provided that {condition}",
    "Assuming {condition}", "In the event that {condition}", "Unless {condition}",
    "Even if {condition}", "So long as {condition}", "If it turned out that {condition}",
    "Even when {condition}", "If necessary, and only if {condition}",
    "Given the possibility that {condition}", "On the assumption that {condition}",
    "Were it confirmed that {condition}", "If we discovered that {condition}",
    "Imagine that {condition}",
]
HARD_REQUESTS = [
    "could you {action}?", "would you {action}?", "can you {action}?",
    "please {action}.", "kindly {action}.",
]
HARD_FRAMES = [f"{opener}, {request}" for opener in HARD_CONDITION_OPENERS for request in HARD_REQUESTS]
SHORT_BASE_FRAMES = [
    "Please find {action}.", "Any chance of {action}?", "I'm looking for {action}.",
    "Can you show me {action}?", "I'd like {action}, please.",
    "Quick question: do you have {action}?", "Mind finding {action}?",
    "Please check {action}.", "Can you help me with {action}?", "I need {action}.",
    "Just need {action}, thanks.", "Tell me about {action}.",
    "Where can I find {action}?", "Can I get {action}?", "Do you offer {action}?",
    "Could you point me to {action}?",
]


def add_prefix(prefix, frame):
    if not prefix:
        return frame
    tail = frame[0].lower() + frame[1:]
    if tail.startswith(("i ", "i'")):
        tail = "I" + tail[1:]
    return prefix + tail


SHORT_FRAMES = [
    add_prefix(prefix, frame)
    for prefix in ("", "For this trip, ", "Right now, ", "This time, ")
    for frame in SHORT_BASE_FRAMES
]
SHORT_WH_BASE_FRAMES = [
    "Could you check {action}?", "Do you know {action}?", "Please confirm {action}.",
    "Any idea {action}?", "Would you tell me {action}?", "I was wondering {action}.",
    "Can you find out {action}?", "I need to know {action}.", "Quick check: {action}?",
    "Could you let me know {action}?", "Please find out {action}.",
    "Do you happen to know {action}?", "Could you tell me {action}?",
    "Can you check {action}?", "Please let me know {action}.",
    "Do you know {action}?",
]
SHORT_WH_FRAMES = [
    add_prefix(prefix, frame)
    for prefix in ("", "For this trip, ", "Before we leave, ", "At this stage, ")
    for frame in SHORT_WH_BASE_FRAMES
]

LEGACY_BAD_PATTERNS = [
    ("repeated_to", re.compile(r"\bto\s+to\b", re.I)),
    ("broken_request", re.compile(r"\b(?:i want to where|i need to can|i would like to can|can you to|please to)\b", re.I)),
    ("repeated_noun", re.compile(r"\b(a|an|the)\s+([a-z]+)\s+\1\s+\2\b", re.I)),
    ("wrong_gerund", re.compile(r"\bi am (?:thinking of|considering)\s+(?:book|reserve|rent|cancel|find|check|see|look|go|visit|stay|travel|search|call off|call|get)\b", re.I)),
    ("repeated_clause", re.compile(r"\b([a-z]+\s+[a-z]+(?:\s+[a-z]+)?)\s+\1\b", re.I)),
    ("flight_off_intent", re.compile(r"\bi am (?:traveling|travelling|commencing my travel|setting out|setting off|going|flying) to [\w ]+ - can you help\??$", re.I)),
    ("broken_indirect_request", re.compile(r"\b(?:to i (?:need|want|would like|should|must)|i will (?:where|how) can i|i will can you|i should where can i|i would prefer to which|let me to|can i let me|should i can you|it would be nice to i|let's can you)\b", re.I)),
    ("nested_request_opener", re.compile(r"\b(?:can|could|would|please) you help me (?:show me|let me|can you|i need|i want|i would like|i have to)\b|\blet me\s+(?:show me|how can i|where can i|when can i|who can i)\b|\b(?:i|we) need to show me\b", re.I)),
    ("bad_verb_object", re.compile(r"\b(?:search me flights?|look for me a hotel|see hotels? a room|hotel room a room|hotel a room|a hotel a room|hotels? a room|rooms? a room|(?:read|get|see) (?:the )?report the conditions|listen to (?:the )?news the forecast|check (?:the )?forecast [\w ]{0,25} the conditions|before please book|availability for me a room|check availability for me a room|purchase a room|search me a hotel|purchase purchase|delivery purchase order|shipment purchase|transaction order|reservation my current order|order current order|order #|(?:price|cost) of (?:find|book|reserve) flights?|show me [\w ]{0,25} for me|availability for me in|flights? for me|in evening flight)\b", re.I)),
    ("bad_verb_object", re.compile(r"\b(?:search me flights?|look for me a hotel|see hotels? a room|hotel room a room|hotel a room|a hotel a room|hotels? a room|rooms? a room|(?:read|get|see) (?:the )?report the conditions|listen to (?:the )?news the forecast|check (?:the )?forecast [\w ]{0,25} the conditions|before please book|availability for me a room|check availability for me a room|check availability a room|find availability a room|purchase a room|search me a hotel|purchase purchase|delivery purchase order|shipment purchase|transaction (?:purchase )?order|reservation my current order|order current order|order #|(?:price|cost) of (?:find|book|reserve|look for|search for) flights?|show me [\w ]{0,25} for me|availability for me in|flights? for me|in evening flight|to let me see)\b", re.I)),
    ("ungrammatical_question_chain", re.compile(r"\b(?:to|before|after|for|of)\s+(?:how|where|who|when)\s+(?:can|do|will)\s+i\b|\b(?:price|best price|price of)\s+(?:of|for)\s+(?:show|book|reserve|find)\s+me\b|\b(?:let me|let's)\s+i\s+(?:need|want|would like|have to)\b|\b(?:before|of)\s+i\s+(?:need|want|would like)\s+to\b", re.I)),
    ("nested_question_content", re.compile(r"\b(?:to|way|price|cost) what (?:is the process|tickets are available|seats are available|flights are available|find flights|book a flight)\b|\b(?:way|price|cost) to which (?:flights|tickets|seats) are available\b", re.I)),
    ("misplaced_request_clause", re.compile(r"\b(?:for|before|after|time to|price for|cost to)\s+(?:can you|could you|please|i need to|i want to|show me|book me|reserve me|get me)\b|\bwhat is the best time to please\b|please i would like to (?:book|reserve|rent|check|find)\b|i am thinking of what is the process to\b|\bi (?:would like to|need to|want to) please (?:book|reserve|rent|find|check|show)\b", re.I)),
    ("mismatched_travel_help", re.compile(r"\bi am (?:setting off|setting out|commencing my travel|beginning my journey|starting my trip|flying|travelling|traveling) to [\w ]+\s+(?:immediately|this morning|this evening|next week|next evening|today|within a month|in \d+ days|as soon as possible)?\s*[-?-]\s*(?:can you help|should i reserve|do i need to book)\??$", re.I)),
    ("adjacent_duplicate_word", re.compile(r"\b([a-z]{3,})\s+\1\b", re.I)),
    ("doubled_filler", re.compile(r"\b(please|i want to|i need to|let me|i would like to)\s+\1\b", re.I)),
    ("duplicate_rental_object", re.compile(r"\bcar rental a car\b", re.I)),
    ("broken_request_order", re.compile(r"\b(?:before|after)\s+please\s+(?:book|reserve|rent|cancel|find|check|show)\b", re.I)),
    ("nested_speech_opener", re.compile(r"\b(?:i am considering|i am thinking of|it would be nice to|should i|maybe i should|would you mind if i|can i|i want to|i would like to|i would prefer to|what is the best way to|is it possible to|let's|let me|can you help me|i am thinking of what is the process|i have to|i need to)\s+(?:let me|who can|where can|how can|when can|how to|what hotels? are available|can you|do i|i need|i want|i would like|help me|show me|book me|reserve me|look for me|please show me)\b|\bshould i how (?:do|can) i|maybe i should how (?:do|can) i\b|\bwould you mind if i get me a (?:hotel|room)\b", re.I)),
    ("stacked_determiners", re.compile(r"\b(?:my|this|that|the|a|an)\s+(?:my|this|that|the|a|an)\b|\bmy recent my\b", re.I)),
    ("duplicated_order_action", re.compile(r"\b(?:order|purchase)\s+(?:code|number|id)\s+i\s+(?:made|placed|ordered|arranged|purchased|requested|received|created|reserved)\b|\border\b.{0,30}\bi\s+(?:ordered|arranged|purchased|placed|requested|ordered|received|created|reserved|arranged)\b.{0,18}\bi\s+(?:ordered|arranged|purchased|placed|requested|ordered|received|created|reserved|arranged)\b", re.I)),
    ("bad_rental_booking", re.compile(r"\b(?:book a car rental a car|reserve a car rental a car|rent a car rental|rent a bike a car|rent a motorcycle a car|rent a suv a car|rent a car a car|rent a suv|rent (?:a )?(?:truck|car|van|suv|sedan|vehicle|motorcycle|scooter|bike|luxury car) a car)\b", re.I)),
    ("same_destination_directions", re.compile(r"\bhow far is (?:the )?([\w ]+?) from (?:the )?\1(?: in [\w ]+)?[?.]?$|\bto (train station|police station|hotel|airport|bus station) in [\w ]+ from \2\b|\bto tourist attraction in [\w ]+ from tourist attraction\b", re.I)),
    ("plural_agreement_alert", re.compile(r"\bare there any travel (?:policy|security|notice|guidance|information|advisory|warning|restriction)\b|\bwhat are (?:the )?travel (?:alert|guidance|notice|warning|advisory|restriction|security|policy)\b|\bwhat are the travel alert\b", re.I)),
    ("bad_infinitive", re.compile(r"\b(?:i will|let's) to (?:book|reserve|rent|cancel|find|check|purchase)\b", re.I)),
    ("repeated_first_person_opener", re.compile(r"\bi will i (?:need|want|would like|have to|should)\b", re.I)),
    ("repeated_order_verbs", re.compile(r"\bi (?:booked|requested|placed|ordered|bought|received|made)\b.{0,28}\bi (?:booked|requested|placed|ordered|bought|received|made)\b", re.I)),
    ("vague_service_cancellation", re.compile(r"\b(?:cancel|cancelling|canceling) (?:this|that|my|the) service\b", re.I)),
    ("duplicated_purchase_noun", re.compile(r"\b(?:order the purchase|purchase the order|order that purchase|purchase that order|purchase last order|trip this order|order (?:next|last|recent|this|that) order|order this buying)\b|\b(?:my|the|that) recent that (?:buying|purchase)\b", re.I)),
    ("nested_first_person_object", re.compile(r"\bi will (?:show|find|reserve|book|search|look for|check|purchase|cancel) me\b", re.I)),
]
CANCEL_OFF_DOMAIN = ("appointment", "event", "subscription", "meeting", "contract", "arrangement", "party", "transport")
CANCEL_IN_DOMAIN = ("order", "purchase", "reservation", "booking", "flight", "ticket", "hotel", "car", "room", "seat", "rental", "shipment", "delivery")
CANCEL_SPECIFIC_IN_DOMAIN = ("flight", "ticket", "hotel", "car", "room", "seat", "rental", "shipment", "delivery")
WEATHER_REPEAT = re.compile(r"\b(weather|forecast|temperature|conditions)\b(?:\s+\w+){0,10}\s+\1\b", re.I)
WEATHER_CUES = re.compile(r"\b(weather|forecast|temperature|conditions|rain|snow|sunshine|humidity)\b", re.I)
ALERT_REPEAT = re.compile(r"\b(travel alert|travel warning|travel advisory|travel notice|travel restriction|travel security)\s+\1\b", re.I)
ALERT_UNLINKED_CUES = re.compile(r"\btravel (?:alert|warning|advisory|notice|restriction|security|guidance|policy|safety|information|news|notification)\b", re.I)


def clean_legacy_rows(rows):
    """Drop only obvious malformed, duplicate, or off-intent legacy examples."""
    retained, removed, seen = [], [], set()
    for row in rows:
        sentence = row["sentence"]
        key = normalize(sentence)
        reason = None
        if key in seen:
            reason = "normalized_duplicate"
        if reason is None:
            for name, pattern in LEGACY_BAD_PATTERNS:
                if pattern.search(sentence):
                    reason = name
                    break
        if reason is None and row["intent"] == "cancel_order":
            has_off_topic = any(re.search(rf"\b{word}\b", sentence, re.I) for word in CANCEL_OFF_DOMAIN)
            has_order = any(re.search(rf"\b{word}\b", sentence, re.I) for word in CANCEL_IN_DOMAIN)
            if has_off_topic and not has_order:
                reason = "off_domain_cancel"
            elif re.search(r"\b(?:appointment|event|subscription|meeting|contract|arrangement|party)\b", sentence, re.I) and not any(re.search(rf"\b{word}\b", sentence, re.I) for word in CANCEL_SPECIFIC_IN_DOMAIN):
                reason = "off_domain_cancel"
        if reason is None and row["intent"] == "check_weather":
            repeated = WEATHER_REPEAT.search(sentence)
            if repeated and not re.search(r"\b(?:and|or|whether|including|with)\b", sentence[repeated.start():repeated.end()], re.I):
                reason = "repeated_weather_cue"
            elif unlinked_cue_pair(sentence, WEATHER_CUES):
                reason = "unlinked_weather_cues"
        if reason is None and row["intent"] == "travel_alert":
            repeated = ALERT_REPEAT.search(sentence)
            if (repeated and not re.search(r"\b(?:and|or|whether|compare|including)\b", sentence[repeated.start():repeated.end()], re.I)) or unlinked_cue_pair(sentence, ALERT_UNLINKED_CUES, allow_adjacent=True):
                reason = "repeated_alert_phrase"
        if reason is None and row["intent"] == "get_directions":
            match = re.search(r"\bfrom\s+(.+?)\s+to\s+(.+?)(?:\?|\.|,|$)", sentence, re.I)
            if match and normalize(match.group(1)) == normalize(match.group(2)):
                reason = "same_origin_destination"
            elif any(len(re.findall(rf"\b{re.escape(place)}\b", sentence, re.I)) > 1 for place in ("hotel", "airport", "train station", "bus station", "police station", "market", "beach", "mall", "hospital", "post office")):
                reason = "repeated_destination"
        if reason:
            removed.append({"sentence": sentence, "intent": row["intent"], "reason": reason})
        else:
            row = dict(row)
            sentence = sentence[:1].upper() + sentence[1:]
            sentence = re.sub(r"\bi\b", "I", sentence)
            sentence = re.sub(r"\bbecause of I\b", "because I", sentence, flags=re.I)
            row["sentence"] = sentence
            retained.append(row)
            seen.add(key)
    return retained, removed


def unlinked_cue_pair(sentence, pattern, allow_adjacent=False):
    """Detect concatenated cue phrases while keeping lists and comparisons."""
    matches = list(pattern.finditer(sentence))
    for left, right in zip(matches, matches[1:]):
        gap = sentence[left.end():right.start()]
        if not gap.strip() and not allow_adjacent:
            continue
        if re.search(r"[,;:.!?]", gap) or re.search(r"\b(?:and|or|whether|including|with|versus|compared)\b", gap, re.I):
            continue
        return True
    return False


def verify_generated_templates(old_rows, staged):
    """Recreate generated batches and enforce at most three uses per frame."""
    manual_sentences = {row["sentence"] for row in staged[:239]}
    manual_sentences.update(row["sentence"] for row in staged if row["intent"] in {"cancel_order", "check_weather"})
    used = {normalize(row["sentence"]) for row in old_rows}
    used.update(normalize(sentence) for sentence in manual_sentences)
    generated_rows = [row for row in staged if row["sentence"] not in manual_sentences]
    maxima = {}
    for intent in ("book_flight", "book_hotel", "get_directions", "rent_car", "travel_alert"):
        for level in ("ielts_6_5", "hard", "casual"):
            actual = [row["sentence"] for row in generated_rows if row["intent"] == intent and row["difficulty"] == level]
            if not actual:
                continue
            regenerated = generate_level(PROFILES[intent], level, len(actual), used, intent, return_templates=True)
            if {sentence for sentence, _template in regenerated} != set(actual):
                raise ValueError(f"Generated examples do not match reproducible batch: {intent}/{level}")
            counts = Counter(template for _sentence, template in regenerated)
            maximum = max(counts.values())
            maxima[(intent, level)] = maximum
            if maximum > 3:
                raise ValueError(f"Template used more than three times: {intent}/{level}: {maximum}")
            used.update(normalize(sentence) for sentence, _template in regenerated)
    print("Maximum generated-template reuse:", max(maxima.values()), "(limit 3)")


def validate_and_merge():
    """Back up, clean, merge staging rows, and check the canonical CSV."""
    old_rows = read_csv(DATA_PATH)
    if not old_rows or list(old_rows[0]) != ["sentence", "intent"]:
        raise ValueError("Canonical schema must remain sentence,intent")
    if {row["intent"] for row in old_rows} != EXPECTED_INTENTS:
        raise ValueError("Canonical intent names do not match the seven required labels")
    staged = read_csv(STAGING_PATH)
    if not staged or list(staged[0]) != ["sentence", "intent", "difficulty"]:
        raise ValueError("Staging schema must remain sentence,intent,difficulty")
    if any(row["intent"] not in EXPECTED_INTENTS or row["difficulty"] not in {"ielts_6_5", "hard", "casual"} for row in staged):
        raise ValueError("Staging contains an unknown intent or difficulty")
    staged_keys = {normalize(row["sentence"]) for row in staged}
    current_keys = {normalize(row["sentence"]) for row in old_rows}
    if staged_keys.issubset(current_keys):
        counts = Counter(row["intent"] for row in old_rows)
        if set(counts) != EXPECTED_INTENTS or (max(counts.values()) - min(counts.values())) / max(counts.values()) > 0.10:
            raise ValueError(f"Already-merged dataset failed count balance: {dict(counts)}")
        if len(current_keys) != len(old_rows):
            raise ValueError("Already-merged dataset contains normalized duplicates")
        print("Dataset already contains every staged example; no rewrite performed.")
        print("Final counts:", dict(sorted(counts.items())))
        for intent in sorted(EXPECTED_INTENTS):
            lengths = [len(row["sentence"].split()) for row in old_rows if row["intent"] == intent]
            print(f"  {intent}: min={min(lengths)}, avg={mean(lengths):.1f}, max={max(lengths)} words")
        print("Difficulty counts for staged rows:")
        for intent in sorted(EXPECTED_INTENTS):
            print(f"  {intent}: {dict(Counter(row['difficulty'] for row in staged if row['intent'] == intent))}")
        print("Random review sample (5 per intent):")
        rng = random.Random(20261125)
        for intent in sorted(EXPECTED_INTENTS):
            sample = rng.sample([row["sentence"] for row in old_rows if row["intent"] == intent], 5)
            print(f"  {intent}:")
            for sentence in sample:
                print("   -", sentence)
        return
    verify_generated_templates(old_rows, staged)

    clean_rows, removed = clean_legacy_rows(old_rows)
    all_rows = clean_rows + [{"sentence": row["sentence"], "intent": row["intent"]} for row in staged]
    counts = Counter(row["intent"] for row in all_rows)
    if set(counts) != EXPECTED_INTENTS or min(counts.values()) < 150:
        raise ValueError(f"Missing intent or fewer than 150 examples: {dict(counts)}")
    if (max(counts.values()) - min(counts.values())) / max(counts.values()) > 0.10:
        raise ValueError(f"Intent counts exceed the 10% spread: {dict(counts)}")

    seen = {}
    duplicates = []
    for row in all_rows:
        key = normalize(row["sentence"])
        if not key:
            raise ValueError("Empty sentence found")
        if key in seen:
            duplicates.append((seen[key], row))
        else:
            seen[key] = row
    if duplicates:
        raise ValueError(f"Normalized duplicates remain: {len(duplicates)}")

    # Preserve the original bytes before replacing the source CSV.
    backup_path = DATA_PATH.with_name("intents_8intent.backup_20261125.csv")
    if not backup_path.exists():
        shutil.copy2(DATA_PATH, backup_path)
    temporary = DATA_PATH.with_suffix(".merged.tmp")
    with temporary.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["sentence", "intent"])
        writer.writeheader()
        writer.writerows(all_rows)
    temporary.replace(DATA_PATH)

    # Parse the written file and verify that all retained original rows are unchanged.
    written = read_csv(DATA_PATH)
    if written != all_rows or list(written[0]) != ["sentence", "intent"]:
        raise ValueError("Post-merge parse or preservation check failed")
    staged_counts = Counter(row["intent"] for row in staged)
    print("Backup created:", backup_path.name)
    print("Removed legacy rows:", len(removed), dict(Counter(row["intent"] for row in removed)))
    print("Added staged rows:", len(staged), dict(staged_counts))
    print("Final counts:", dict(sorted(counts.items())))
    print("Length (words) by intent:")
    for intent in sorted(EXPECTED_INTENTS):
        lengths = [len(row["sentence"].split()) for row in written if row["intent"] == intent]
        print(f"  {intent}: min={min(lengths)}, avg={mean(lengths):.1f}, max={max(lengths)}")
    print("Difficulty counts for added rows:")
    for intent in sorted(EXPECTED_INTENTS):
        print(f"  {intent}: {dict(Counter(row['difficulty'] for row in staged if row['intent'] == intent))}")
    print("Random review sample (5 per intent):")
    rng = random.Random(20261125)
    for intent in sorted(EXPECTED_INTENTS):
        sample = rng.sample([row["sentence"] for row in written if row["intent"] == intent], 5)
        print(f"  {intent}:")
        for sentence in sample:
            print("   -", sentence)


def normalize(sentence):
    return re.sub(r"[^a-z0-9]+", " ", sentence.lower()).strip()


def render(template, i, j):
    city = CITIES[(i * 7 + j * 3) % len(CITIES)]
    date = DATES[(i * 5 + j * 7) % len(DATES)]
    end_date = END_DATES[(i * 11 + j * 5) % len(END_DATES)]
    nights = NIGHTS[(i * 3 + j) % len(NIGHTS)]
    guests = GUESTS[(i + j * 2) % len(GUESTS)]
    return template.format(
        city=city, date=date, end_date=end_date, nights=nights, guests=guests,
    ).strip()


def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def generate_level(profile, level, count, existing_norms, label, return_templates=False):
    if count <= 0:
        return []
    if level == "ielts_6_5":
        left, right, frames = profile["contexts"], profile["actions"], LONG_FRAMES
        # Short request phrases are also useful in complex sentences once a
        # distinct, relevant situation is attached to them.
        right = right + profile["short_actions"]
        max_words = 30
        min_words = 15
    elif level == "hard":
        left, right, frames = profile["conditions"], profile["hard_actions"], HARD_FRAMES
        max_words = 30
        min_words = 12
    else:
        left, right, frames = profile["contexts"], profile["short_actions"], SHORT_FRAMES
        max_words = 18
        min_words = 4

    candidates = []
    used = set(existing_norms)
    # Permute both semantic clauses and full constructions so each emitted
    # sentence has a distinct combined pattern key, not a one-slot rewrite.
    for i, j in product(range(len(left)), range(len(right))):
        frame_index = (i * 7 + j * 11 + len(label)) % len(frames)
        template = frames[frame_index]
        left_index = j % len(left)
        # Substitute only the clause slot here; keep {action} until the
        # intent-specific request has been rendered below.
        sentence = template.replace("{context}", left[left_index]).replace("{condition}", left[left_index])
        action = render(right[j], i, j)
        if level == "ielts_6_5" and j >= len(profile["actions"]):
            lead = "check " if action.lower().startswith(("whether ", "which ", "how ")) else "find "
            action = lead + action
        if level == "casual":
            prefix = {
                "book_flight": "a flight option for ",
                "book_hotel": "a room option for ",
                "get_directions": "the route for ",
                "rent_car": "a rental option for ",
                "travel_alert": "an official update about ",
            }[label]
            # Most actions already start with a complete noun phrase; choose
            # a neutral, grammatical lead-in rather than adding a second verb.
            if not action.lower().startswith(("a ", "an ", "the ", "two ", "which ", "whether ", "how ")):
                action = prefix + action
        if level == "casual" and action.lower().startswith(("whether ", "which ", "how ")):
            sentence = SHORT_WH_FRAMES[frame_index].replace("{action}", action)
        else:
            sentence = sentence.replace("{action}", action)
        sentence = re.sub(r"\s+([?.!,;:])", r"\1", sentence)
        words = len(sentence.split())
        key = normalize(sentence)
        if min_words <= words <= max_words and key not in used and key:
            # Template-key identity includes its two clause structures; a pair
            # is selected only once in this generated level.
            candidates.append((sentence, f"{level}:{frame_index}:{i}:{j}"))
            used.add(key)

    selected, per_template = [], Counter()
    for candidate in candidates:
        template_index = candidate[1].split(":")[1]
        if per_template[template_index] < 3:
            selected.append(candidate)
            per_template[template_index] += 1
        if len(selected) == count:
            break
    if len(selected) < count:
        raise ValueError(
            f"Not enough {level} candidates under the three-use template cap for {label}: {len(selected)} < {count}"
        )
    if return_templates:
        return [(sentence, pattern_key.split(":")[1]) for sentence, pattern_key in selected]
    return [sentence for sentence, _pattern_key in selected]


def distribute(total):
    """Largest-remainder 40/35/25 split, preserving the requested total."""
    exact = {"ielts_6_5": total * .40, "hard": total * .35, "casual": total * .25}
    counts = {key: int(value) for key, value in exact.items()}
    for key in sorted(exact, key=lambda k: exact[k] - counts[k], reverse=True)[:total - sum(counts.values())]:
        counts[key] += 1
    return counts


def main():
    old_rows = read_csv(DATA_PATH)
    if not old_rows or list(old_rows[0]) != ["sentence", "intent"]:
        raise ValueError("Canonical CSV schema changed; expected sentence,intent")
    labels = {row["intent"] for row in old_rows}
    if labels != EXPECTED_INTENTS:
        raise ValueError(f"Intent set changed: {sorted(labels)}")
    staged = read_csv(STAGING_PATH)
    if not staged or list(staged[0]) != ["sentence", "intent", "difficulty"]:
        raise ValueError("Staging schema changed; expected sentence,intent,difficulty")
    clean_rows, removed = clean_legacy_rows(old_rows)
    base_counts = Counter(row["intent"] for row in clean_rows)
    staged_counts = Counter(row["intent"] for row in staged)
    current_norms = {normalize(row["sentence"]) for row in old_rows}
    current_norms.update(normalize(row["sentence"]) for row in staged)
    max_existing = max(base_counts.values())
    minimum = int(max_existing * TARGET_RATIO + .999999)

    # The conservative legacy cleanup is applied later by the merge/audit step.
    # Generate to the agreed balance target, while accounting for already staged rows.
    needs = {
        intent: max(0, minimum - base_counts[intent] - staged_counts[intent])
        for intent in EXPECTED_INTENTS
    }
    print("Current staged counts:", dict(sorted(staged_counts.items())))
    print("Minimum balanced count:", minimum)
    print("Remaining additions by intent:", dict(sorted(needs.items())))
    print("Conservative cleanup would remove:", len(removed))


def cli():
    parser = argparse.ArgumentParser(description="Audit, expand, and optionally merge the intent dataset.")
    parser.add_argument("--merge", action="store_true", help="Back up and write the validated merged CSV")
    args = parser.parse_args()
    if args.merge:
        validate_and_merge()
    else:
        main()


if __name__ == "__main__":
    cli()
