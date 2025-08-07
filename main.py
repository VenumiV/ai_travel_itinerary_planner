import os

from PyObjCTools.TestSupport import fourcc
import json
from datetime import datetime
import openai
import os
from openai import api_key
from dotenv import load_dotenv



#from assistant import get_ai_response

class Destination:
    def __init__(self, city,country,start_date, end_date,budget,activities):
        self.city = city
        self.country = country
        self.start_date = start_date
        self.end_date = end_date
        self.budget = budget
        self.activities = activities

    def update_details(self,city=None,country=None,start_date=None,end_date=None,budget=None,activities=None):
           if city:
               self.city = city
           if country:
               self.country = country
           if start_date:
               self.start_date = start_date
           if end_date:
               self.end_date = end_date
           if budget:
               self.budget = budget
           if activities:
               self.activities = activities

    def __str__(self):
        return f'{self.city} {self.country} {self.start_date} {self.end_date} {self.budget}'

    def to_dict(self):
        return {
            'city': self.city,
            'country': self.country,
            'start_date': self.start_date,
            'end_date': self.end_date,
            'budget': self.budget,
            'activities': self.activities,
        }

    def from_dict(data):

        return Destination(
            data['city'],
            data['country'],
            data['start_date'],
            data['end_date'],
            data['budget'],
            data['activities']
        )


class AITravelAssistant:
    def __init__(self, api_key):
        openai.api_key = api_key

    def generate_itinerary(self, destination):
        prompt = f"Generate a 3-day travel itinerary for a trip to {destination}."
        try:
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a helpful travel assistant."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.7
            )
            itinerary = response.choices[0].message['content']
            return itinerary
        except Exception as e:
            return f"Error generating itinerary: {e}"

    def generate_budget_tips(self, destination):
        prompt = f"Give me 5 budget travel tips for visiting {destination}."
        try:
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a budget travel expert."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.7
            )
            tips = response.choices[0].message['content']
            return tips
        except Exception as e:
            return f"Error generating budget tips: {e}"

class ItineraryManager:
       def __init__(self,api_key,destinations=None):
         self.destinations = []
         self.assistant = AITravelAssistant(api_key)

       def add_destination(self):
            city = input('Enter city: ')
            country = input('Enter country: ')
            #start_date = input('Enter start date: ')
            #end_date = input('Enter end date: ')
            while True:
                start_date = input('Enter start date (YYYY-MM-DD): ').strip()
                try:
                    datetime.strptime(start_date, '%Y-%m-%d')
                    break
                except ValueError:
                    print("Invalid start date format. Please use YYYY-MM-DD.")

            while True:
                end_date = input('Enter end date (YYYY-MM-DD): ').strip()
                try:
                    datetime.strptime(end_date, '%Y-%m-%d')
                    break
                except ValueError:
                    print("Invalid end date format. Please use YYYY-MM-DD.")
            while True:
                budget = input('Enter budget: ')
                try:
                    budget = int(budget)
                    if budget < 0:
                        print("Budget must be a positive number.")
                    else:
                        break
                except ValueError:
                    print("Budget must be a number.")


            activities = input('Enter activities: ')
            activity   = [a.strip() for a in activities.split(',')]
            destination = Destination(city, country, start_date, end_date, budget, [a.strip() for a in activity])
            self.destinations.append(destination)



       def remove_destination(self):
            city = input('Enter city: ').strip().lower()
            country = input('Enter country: ')
            before = len(self.destinations)
            self.destinations = [
                d for d in self.destinations
                if not (d.city.lower() == city and d.country.lower() == country)
            ]
            after = len(self.destinations)
            if before == after:
                print("Destination not found.")
            else:
                print("Destination removed successfully.")


       def update_destination(self):
          city = input('Enter city to update: ').strip().lower()
          for destination in self.destinations:
              if destination.city.lower()== city:
                  print("Leave blank to keep current value.")
                  new_city = input(f"New City (current: {destination.city}): ") or destination.city
                  new_country = input(f"New Country (current: {destination.country}): ") or destination.country
                  new_start = input(f"New Start Date (current: {destination.start_date}): ") or destination.start_date
                  new_end = input(f"New End Date (current: {destination.end_date}): ") or destination.end_date
                  new_budget = input(f"New Budget (current: {destination.budget}): ") or destination.budget
                  new_activities = input(f"New Activities (comma-separated, current: {', '.join(destination.activities)}): ")
                  new_activities = [a.strip() for a in new_activities.split(",")] if new_activities else destination.activities
                  destination.update_details(new_city, new_country, new_start, new_end, new_budget, new_activities)
                  print("Updated successfully.")
                  return
          print("Destination not found.")

       def view_destinations(self):
          if not self.destinations:
              print("No destinations selected.")
          for destination in self.destinations:
              print(destination.to_dict())

       def search_destination(self):
            keyword = input('Enter keyword: ').strip().lower()
            found = False
            for destination in self.destinations:
                dest_data = destination.to_dict()
                if any(keyword in str(value).lower() for value in dest_data.values()):
                    print(dest_data)
                    found = True
            if not found:
                print("No destination found.")

       def save_to_file(self,filename="itinerary_data.json"):
           destination_dicts = [d.to_dict() for d in self.destinations]
           with open(filename, "w") as f:
               json.dump(destination_dicts, f, indent=4)
           print("Itinerary saved successfully.")


       def load_from_file(self,filename = "itinerary_data.json"):
           try:
               with open(filename, "r") as f:
                   data = json.load(f)
                   self.destinations = [Destination.from_dict(d) for d in data]
               print("Itinerary loaded successfully.")
           except FileNotFoundError:
               print("No saved file found.")

       def use_ai_assistant(self):
           if not self.destinations:
               print("No destinations available. Add one first.")
               return

           print("\nSelect a destination to generate AI suggestions:")
           for idx, dest in enumerate(self.destinations, start=1):
               print(f"{idx}. {dest.city}, {dest.country}")

           try:
               choice = int(input("Enter destination number: ")) - 1
               if choice < 0 or choice >= len(self.destinations):
                   print("Invalid selection.")
                   return

               selected_dest = self.destinations[choice]
               destination_str = f"{selected_dest.city}, {selected_dest.country}"

               print("\n=== AI-Generated Itinerary ===")
               print(self.assistant.generate_itinerary(destination_str))

               print("\n=== Budget Travel Tips ===")
               print(self.assistant.generate_budget_tips(destination_str))

           except ValueError:
               print("Invalid input. Please enter a number.")

       def display_menu(self):
            while True:
                print("\n=== Travel Itinerary Manager ===")
                print("1. Add Destination")
                print("2. Remove Destination")
                print("3. Update Destination")
                print("4. View All Destinations")
                print("5. Search Destination")
                print("6. AI Travel Assistant")
                print("7. Save Itinerary")
                print("8. Load Itinerary")
                print("9. Exit")
                choice = input("Choose an option: ")

                if choice == "1":
                    self.add_destination()
                elif choice == "2":
                    self.remove_destination()
                elif choice == "3":
                    self.update_destination()
                elif choice == "4":
                    self.view_destinations()
                elif choice == "5":
                    self.search_destination()
                elif choice == "6":
                    self.use_ai_assistant()
                elif choice == "7":
                    self.save_to_file()
                elif choice == "8":
                    self.load_from_file()
                elif choice == "9":
                    print("Exiting...")
                    self.save_to_file()
                    break
                else:
                     print("Invalid choice. Try again.")

load_dotenv()
print("Loaded key:", os.getenv("OPENAI_API_KEY"))
openai.api_key = os.getenv("OPENAI_API_KEY")
#manager.save_to_file()
manager = ItineraryManager(api_key)
manager.destinations = [
    Destination("Paris", "France", "2025-08-10", "2025-08-15", 1200, ["Eiffel Tower", "Louvre Museum"]),
    Destination("Tokyo", "Japan", "2025-09-01", "2025-09-07", 1800, ["Shinjuku", "Mount Fuji Tour"])
]


#manager.save_to_file()
manager.load_from_file(filename="itinerary_data.json")
manager.display_menu()
