import requests
import json
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import numpy as np
import matplotlib.pyplot as plt

class PokemonTypeChart:
    def __init__(self):
        self.types = [
            'normal', 'fire', 'water', 'electric', 'grass', 'ice', 'fighting',
            'poison', 'ground', 'flying', 'psychic', 'bug', 'rock', 'ghost',
            'dragon', 'dark', 'steel', 'fairy'
        ]
        self.type_matrix = {}
        self.damage_chart = []
        
    def fetch_type_data(self):
        """Fetch type effectiveness data from PokéAPI"""
        print("Fetching Pokémon type data from PokéAPI...")
        
        for type_name in self.types:
            print(f"Fetching data for {type_name.capitalize()} type...")
            try:
                url = f"https://pokeapi.co/api/v2/type/{type_name}/"
                response = requests.get(url)
                response.raise_for_status()
                data = response.json()
                
                # Initialize damage relations for this type
                damage_relations = {
                    'no_damage_to': [t['name'] for t in data['damage_relations']['no_damage_to']],
                    'half_damage_to': [t['name'] for t in data['damage_relations']['half_damage_to']],
                    'double_damage_to': [t['name'] for t in data['damage_relations']['double_damage_to']],
                    'no_damage_from': [t['name'] for t in data['damage_relations']['no_damage_from']],
                    'half_damage_from': [t['name'] for t in data['damage_relations']['half_damage_from']],
                    'double_damage_from': [t['name'] for t in data['damage_relations']['double_damage_from']]
                }
                
                self.type_matrix[type_name] = damage_relations
                
                # Add delay to be respectful to the API
                time.sleep(0.5)
                
            except requests.RequestException as e:
                print(f"Error fetching data for {type_name}: {e}")
                return False
        
        print("Successfully fetched all type data!")
        return True
    
    def build_damage_chart(self):
        """Build the 2D damage multiplier matrix"""
        print("Building damage multiplier matrix...")
        
        # Initialize matrix with 1.0 (neutral damage)
        self.damage_chart = [[1.0 for _ in range(len(self.types))] for _ in range(len(self.types))]
        
        for defender_idx, defender in enumerate(self.types):
            for attacker_idx, attacker in enumerate(self.types):
                # Check attacker's damage relations
                if attacker in self.type_matrix:
                    attacker_data = self.type_matrix[attacker]
                    
                    if defender in attacker_data['no_damage_to']:
                        self.damage_chart[defender_idx][attacker_idx] = 0.0
                    elif defender in attacker_data['half_damage_to']:
                        self.damage_chart[defender_idx][attacker_idx] = 0.5
                    elif defender in attacker_data['double_damage_to']:
                        self.damage_chart[defender_idx][attacker_idx] = 2.0
        
        print("Damage multiplier matrix built successfully!")
    
    def get_multiplier(self, attacker, defender):
        """Get damage multiplier for attacker vs defender"""
        try:
            attacker_idx = self.types.index(attacker.lower())
            defender_idx = self.types.index(defender.lower())
            return float(self.damage_chart[defender_idx][attacker_idx])
        except ValueError:
            return None
    
    def get_defender_row(self, defender):
        """Get all damage multipliers for a defending type"""
        try:
            defender_idx = self.types.index(defender.lower())
            return {
                "defender": defender.capitalize(),
                "from_attackers": {
                    attacker.capitalize(): self.damage_chart[defender_idx][idx] 
                    for idx, attacker in enumerate(self.types)
                }
            }
        except ValueError:
            return None
    
    def get_attacker_column(self, attacker):
        """Get all damage multipliers for an attacking type"""
        try:
            attacker_idx = self.types.index(attacker.lower())
            return {
                "attacker": attacker.capitalize(),
                "to_defenders": {
                    defender.capitalize(): self.damage_chart[idx][attacker_idx] 
                    for idx, defender in enumerate(self.types)
                }
            }
        except ValueError:
            return None
    
    def print_chart(self):
        """Display the damage chart using matplotlib"""
        print("\nGenerating Pokémon Type Effectiveness Chart with matplotlib...")
        
        # Convert matrix to numpy array for easier handling
        matrix = np.array(self.damage_chart)
        
        # Create the plot
        fig, ax = plt.subplots(figsize=(14, 12))
        
        # Create heatmap with custom colors
        # Define colors for different multipliers
        colors = {0: '#000000', 0.5: '#bb2525', 1: '#ffffff', 2: "#12259f"}
        
        # Create color matrix
        color_matrix = np.zeros((*matrix.shape, 3))  # RGB values
        for i in range(matrix.shape[0]):
            for j in range(matrix.shape[1]):
                val = matrix[i, j]
                if val == 0:
                    color_matrix[i, j] = [0, 0, 0]      # Black for immunity
                elif val == 0.5:
                    color_matrix[i, j] = [1, 0, 0]      # Red for resistance
                elif val == 2.0:
                    color_matrix[i, j] = [0, 1, 0]      # Green for weakness
                else:
                    color_matrix[i, j] = [1, 1, 1]      # White for neutral
        
        # Display the matrix
        ax.imshow(color_matrix, aspect='equal')
        
        # Add text annotations
        for i in range(len(self.types)):
            for j in range(len(self.types)):
                val = matrix[i, j]
                if val == 0:
                    text = '0'
                elif val == 0.5:
                    text = '½'
                elif val == 2.0:
                    text = '2'
                else:
                    text = '1'
                
                # Choose text color based on background
                text_color = 'white' if val == 0 else 'black'
                ax.text(j, i, text, ha='center', va='center', 
                       fontsize=10, fontweight='bold', color=text_color)
        
        # Set labels
        type_names = [t.capitalize() for t in self.types]
        ax.set_xticks(range(len(self.types)))
        ax.set_yticks(range(len(self.types)))
        ax.set_xticklabels(type_names, rotation=45, ha='right')
        ax.set_yticklabels(type_names)
        
        # Labels and title
        ax.set_xlabel('Attacking Type', fontsize=12, fontweight='bold')
        ax.set_ylabel('Defending Type', fontsize=12, fontweight='bold')
        ax.set_title('Pokémon Type Effectiveness Chart\n(Rows = Defenders, Columns = Attackers)', 
                    fontsize=14, fontweight='bold', pad=20)
        
        # Add legend
        legend_elements = [
            plt.Rectangle((0,0),1,1, facecolor='#000000', label='0 - Immune'),
            plt.Rectangle((0,0),1,1, facecolor='#bb2525', label='½ - Resistant'),
            plt.Rectangle((0,0),1,1, facecolor='#ffffff', edgecolor='black', label='1 - Neutral'),
            plt.Rectangle((0,0),1,1, facecolor='#129f5b', label='2 - Weak')
        ]
        ax.legend(handles=legend_elements, loc='upper left', bbox_to_anchor=(1.02, 1))
        
        # Adjust layout to prevent label cutoff
        plt.tight_layout()
        
        # Show the plot
        plt.show()
        
        print("Chart displayed successfully!")

class TypeChartHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_url = urlparse(self.path)
        query_params = parse_qs(parsed_url.query)
        
        try:
            if 'attacker' in query_params and 'defender' in query_params:
                # Endpoint: ?attacker={type}&defender={type}
                attacker = query_params['attacker'][0]
                defender = query_params['defender'][0]
                multiplier = type_chart.get_multiplier(attacker, defender)
                
                if multiplier is not None:
                    response = {
                        "attacker": attacker.capitalize(),
                        "defender": defender.capitalize(),
                        "multiplier": multiplier
                    }
                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    self.wfile.write(json.dumps(response, indent=2).encode())
                else:
                    self.send_error(400, "Invalid type name")
                    
            elif 'defender' in query_params:
                # Endpoint: ?defender={type}
                defender = query_params['defender'][0]
                response = type_chart.get_defender_row(defender)
                
                if response:
                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    self.wfile.write(json.dumps(response, indent=2).encode())
                else:
                    self.send_error(400, "Invalid defender type")
                    
            elif 'attacker' in query_params:
                # Endpoint: ?attacker={type}
                attacker = query_params['attacker'][0]
                response = type_chart.get_attacker_column(attacker)
                
                if response:
                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    self.wfile.write(json.dumps(response, indent=2).encode())
                else:
                    self.send_error(400, "Invalid attacker type")
            else:
                # Default endpoint - show available types
                response = {
                    "message": "Pokémon Type Chart API",
                    "available_types": [t.capitalize() for t in type_chart.types],
                    "supported_endpoints": {
                        "specific_matchup": "?attacker={type}&defender={type} - Get damage multiplier for specific matchup",
                        "defender_effectiveness": "?defender={type} - Get all damage taken by defender type",
                        "attacker_effectiveness": "?attacker={type} - Get all damage dealt by attacker type"
                    },
                    "example_usage": [
                        "localhost:8000?attacker=Fire&defender=Grass",
                        "localhost:8000?defender=Water", 
                        "localhost:8000?attacker=Electric"
                    ]
                }
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps(response, indent=2).encode())
                
        except Exception as e:
            self.send_error(500, f"Internal server error: {str(e)}")
    
    def log_message(self, format, *args):
        """Override to customize logging"""
        print(f"[{self.address_string()}] {format % args}")

def run_server():
    """Run the HTTP server"""
    server_address = ('localhost', 8000)
    httpd = HTTPServer(server_address, TypeChartHandler)
    print(f"\nServer running at http://localhost:8000")
    print("\nSupported endpoint patterns:")
    print(" --> http://localhost:8000?attacker=Fire&defender=Grass")
    print(" --> http://localhost:8000?defender=Grass")
    print(" --> http://localhost:8000?attacker=Fire")
    print("\nPress Ctrl+C to stop the server")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        httpd.server_close()

# Global type chart instance
type_chart = PokemonTypeChart()

def main():
    print("=== Pokémon Type Chart Generator ===")
    
    # Fetch data from PokéAPI
    if not type_chart.fetch_type_data():
        print("Failed to fetch type data. Exiting.")
        return
    
    # Build the damage multiplier matrix
    type_chart.build_damage_chart()
    
    # Print the chart for reference
    type_chart.print_chart()
    
    # Start HTTP server
    run_server()

if __name__ == "__main__":
    main()