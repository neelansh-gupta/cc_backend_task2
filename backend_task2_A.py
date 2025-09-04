import requests
import json
import sys
import time

def get_pokemon_data(pokemon_name_or_id):
    """
    Get Pokemon data from PokéAPI
    """
    # Convert to lowercase and remove spaces for API call
    pokemon_identifier = str(pokemon_name_or_id).lower().strip()
    
    # API URL
    url = f"https://pokeapi.co/api/v2/pokemon/{pokemon_identifier}/"
    
    try:
        print(f"Fetching data for: {pokemon_name_or_id}")
        response = requests.get(url)
        
        # Check if request was successful
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Error: Could not find Pokemon '{pokemon_name_or_id}'")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data for {pokemon_name_or_id}: {e}")
        return None

def get_pokemon_species_data(species_url):
    """
    Get Pokemon species data to check if it's legendary or mythical
    """
    try:
        response = requests.get(species_url)
        if response.status_code == 200:
            return response.json()
        else:
            return None
    except requests.exceptions.RequestException as e:
        print(f"Error fetching species data: {e}")
        return None

def extract_pokemon_info(pokemon_data, species_data):
    """
    Extract only the required information from Pokemon data
    """
    # Extract abilities
    abilities = []
    for ability in pokemon_data.get('abilities', []):
        abilities.append(ability['ability']['name'])
    
    # Extract types
    types = []
    for type_info in pokemon_data.get('types', []):
        types.append(type_info['type']['name'])
    
    # Extract legendary and mythical status from species data
    is_legendary = False
    is_mythical = False
    
    if species_data:
        is_legendary = species_data.get('is_legendary', False)
        is_mythical = species_data.get('is_mythical', False)
    
    return {
        "abilities": abilities,
        "types": types,
        "is_legendary": is_legendary,
        "is_mythical": is_mythical
    }

def read_pokemon_list(filename):
    """
    Read Pokemon names/IDs from text file
    """
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            # Read each line and remove whitespace
            pokemon_list = [line.strip() for line in file if line.strip()]
        return pokemon_list
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found!")
        return None
    except Exception as e:
        print(f"Error reading file: {e}")
        return None

def main():
    # Check if filename is provided as command line argument
    if len(sys.argv) > 1:
        output_filename = sys.argv[1]
    else:
        output_filename = "pokemon_data.json"
    
    # Read Pokemon list from pokemon.txt
    input_filename = "pokemon.txt"
    pokemon_list = read_pokemon_list(input_filename)
    
    if pokemon_list is None:
        return
    
    print(f"Found {len(pokemon_list)} Pokemon to process")
    print(f"Output will be saved to: {output_filename}")
    
    # Dictionary to store all Pokemon data
    all_pokemon_data = {}
    
    # Process each Pokemon
    for pokemon in pokemon_list:
        print(f"\n--- Processing {pokemon} ---")
        
        # Get Pokemon data from API
        pokemon_data = get_pokemon_data(pokemon)
        
        if pokemon_data:
            # Get species data for legendary/mythical info
            species_url = pokemon_data.get('species', {}).get('url', '')
            species_data = get_pokemon_species_data(species_url)
            
            # Extract required information
            filtered_data = extract_pokemon_info(pokemon_data, species_data)
            
            # Use the Pokemon's official name as the key
            pokemon_name = pokemon_data['name'].capitalize()
            all_pokemon_data[pokemon_name] = filtered_data
            
            print(f"Successfully processed {pokemon_name}")
        else:
            print(f"Failed to process {pokemon}")
        
        # Small delay to be respectful to the API
        time.sleep(0.5)
    
    # Save to JSON file
    try:
        with open(output_filename, 'w', encoding='utf-8') as json_file:
            json.dump(all_pokemon_data, json_file, indent=2, ensure_ascii=False)
        
        print(f"\n🎉 Successfully created '{output_filename}' with {len(all_pokemon_data)} Pokemon!")
            
    except Exception as e:
        print(f"Error saving JSON file: {e}")

if __name__ == "__main__":
    main()