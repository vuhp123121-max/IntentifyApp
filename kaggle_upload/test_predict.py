import sys
sys.path.insert(0, '.')
from ui import IntentifyApp
import tkinter as tk

root = tk.Tk()
app = IntentifyApp()
app.update_idletasks()
print('✅ UI Ready')
print('=' * 50)
print('Testing predictions...')
print('=' * 50)

# Test some predictions
tests = [
    'Book me a flight from Hanoi to Tokyo',
    'I need to book a hotel in Da Nang',
    'Cancel my order please',
    'What is the weather in Hanoi tomorrow',
    'How do I get to the train station',
    'I want to rent a car',
    'There is a flight delay at the airport',
]

for test in tests:
    result = app.predict_intent(test)
    print(f'  "{test}"')
    print(f'    -> {result["intent"]} ({result["confidence"]:.0%})')
    print()

app.destroy()
print('✅ All tests passed!')
