from enum import Enum

class BloodType(Enum):
	A_POS = "Apositive"
	A_NEG = "Anegative"
	B_POS = "Bpositive"
	B_NEG = "Bnegative"
	AB_POS = "ABpositive"
	AB_NEG = "ABnegative"
	O_POS = "Opositive"
	O_NEG = "Onegative"

def parse_blood_type(user_input: str) -> BloodType:
	"""
	Convert user input to a BloodType enum value. Handles case and common input variations.
	Raises ValueError if input is invalid.
	"""
	normalized = user_input.strip().replace(' ', '').upper().replace('POSITIVE', '+').replace('NEGATIVE', '-')
	mapping = {
		'A+': BloodType.A_POS,
		'A-': BloodType.A_NEG,
		'B+': BloodType.B_POS,
		'B-': BloodType.B_NEG,
		'AB+': BloodType.AB_POS,
		'AB-': BloodType.AB_NEG,
		'O+': BloodType.O_POS,
		'O-': BloodType.O_NEG,
	}
	if normalized in mapping:
		return mapping[normalized]
	raise ValueError(f"Invalid blood type: {user_input}")

import requests

def get_blood_units(blood_type: BloodType) -> int:
	"""
	Fetch the number of units for the given blood type from the API.
	"""
	# Convert enum value to API group format (A+, O-, etc. to Apositive, Onegative, etc.)
	bt = blood_type.value
	url = f"https://blood-group-api.wl.r.appspot.com/api/blood_units_by_group?group={bt}"
	response = requests.get(url)
	if response.status_code == 200:
		try:
			data = response.json()
			return data.get("blood_availability", None).get("units_available", 0)
		except Exception:
			raise Exception(f"API response not JSON: {response.text}")
	else:
		raise Exception(f"API request failed with status code {response.status_code}: {response.text}")

if __name__ == "__main__":
	user_input = input("Enter blood type (e.g., A+, O-, AB+): ")
	try:
		blood_type = parse_blood_type(user_input)
		units = get_blood_units(blood_type)
		print(f"Units available for {blood_type.value}: {units}")
	except ValueError as ve:
		print(ve)
	except Exception as e:
		print(f"Error: {e}")