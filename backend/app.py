from flask import Flask, request, jsonify
from flask_cors import CORS
import uuid
import random
import openai
import json
from config import Config
from game_logic import GameLogic

# Initialize configuration
Config.validate()
openai.api_key = Config.OPENAI_API_KEY
# Global game storage
games = {}

app = Flask(__name__)
CORS(app)

# Initialize game logic
game_logic = GameLogic(sides=Config.DEFAULT_SIDES)


def roll_dice(num_dice, sides=6):
    """Roll dice and return results"""
    return [random.randint(1, sides) for _ in range(num_dice)]


def get_ai_response(prompt):
    """Get response from GPT"""
    try:
        response = openai.ChatCompletion.create(
            model=Config.OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"OpenAI API Error: {e}")
        return None


def create_new_game(game_id=None, order_of_play=None):
    """Initialize a new game"""
    if not game_id:
        game_id = str(uuid.uuid4())
    
    games[game_id] = {
        'd_player': Config.DEFAULT_DICE_PLAYER,
        'd_ai': Config.DEFAULT_DICE_AI,
        'wins_player': 0,
        'wins_AI': 0,
        'r_player': roll_dice(Config.DEFAULT_DICE_PLAYER),
        'r_ai': roll_dice(Config.DEFAULT_DICE_AI),
        'last_call': None,
        'order': order_of_play,
        'current_player': 'human' if order_of_play == 'y' else 'AI'
    }
    
    game = games[game_id]
    
    response = {
        'game_id': game_id,
        'd_player': game['d_player'],
        'd_ai': game['d_ai'],
        'sides': Config.DEFAULT_SIDES,
        'players': []
    }
    
    if order_of_play == "y":
        # Human goes first
        response['players'] = [
            {'name': 'Human', 'roll': game['r_player']},
            {'name': 'AI', 'roll': 'Private'}
        ]
        # Generate available calls for human
        total_dice = game['d_player'] + game['d_ai']
        response['all_calls'] = game_logic.generate_available_calls(None, total_dice)
    else:
        # AI goes first
        response['players'] = [
            {'name': 'AI', 'roll': 'Private'},
            {'name': 'Human', 'roll': game['r_player']}
        ]
    
    return response


def continue_game(game_id, choice):
    """Continue an existing game with player's choice"""
    if game_id not in games:
        return {'error': 'Game not found'}
    
    game = games[game_id]
    response = {
        'player_human': 'human',
        'player_AI': 'AI',
        'actions': []
    }
    
    total_dice = game['d_player'] + game['d_ai']
    
    # AI goes first scenario
    if game['current_player'] == 'AI' and game['last_call'] is None:
        ai_call = get_ai_first_move(game)
        if ai_call:
            game['last_call'] = ai_call
            response['actions'].append({
                'call_AI': game_logic.format_call(*ai_call)
            })
            game['current_player'] = 'human'
            
            # Generate available calls for human
            available_calls = game_logic.generate_available_calls(ai_call, total_dice)
            response[game_id] = {'available_calls': available_calls}
        
        return response
    
    # Process human's move
    if choice == 'lie':
        # Human calls liar
        if game['last_call'] is None:
            response['actions'].append({'error': 'Cannot call liar on first move'})
            return response
        
        is_good = game_logic.evaluate_call(game['r_player'], game['r_ai'], game['last_call'])
        
        response['actions'].append({
            'call_human': 'lie'
        })
        response['actions'].append({
            'rolls': f"The rolls were {game['r_player']} and {game['r_ai']}"
        })
        
        if is_good:
            # Call was good, human loses
            game['wins_AI'] += 1
            game['d_player'] -= 1
            response['actions'].append({
                'result': f"The call {game_logic.format_call(*game['last_call'])} was good!",
                'winner_loser': f"🧑 loses and 🤖 wins!",
                'score': f"Human {game['wins_player']} - {game['wins_AI']} AI"
            })
            
            if game['d_player'] == 0:
                response['actions'].append({'overall_result': "🤖 wins all the rounds!"})
                del games[game_id]
            else:
                # Start new round
                new_game = create_new_game(game_id=game_id, order_of_play='n')
                response.update(new_game)
        else:
            # Call was a bluff, AI loses
            game['wins_player'] += 1
            game['d_ai'] -= 1
            response['actions'].append({
                'result': f"The call {game_logic.format_call(*game['last_call'])} was a bluff!",
                'winner_loser': f"🧑 wins and 🤖 loses!",
                'score': f"Human {game['wins_player']} - {game['wins_AI']} AI"
            })
            
            if game['d_ai'] == 0:
                response['actions'].append({'overall_result': "🧑 wins all the rounds!"})
                del games[game_id]
            else:
                # Start new round
                new_game = create_new_game(game_id=game_id, order_of_play='y')
                response.update(new_game)
        
        return response
    
    # Human makes a regular call
    parsed = game_logic.parse_choice(choice)
    if not parsed:
        response['actions'].append({'error': 'Invalid choice format'})
        return response
    
    n, d = parsed
    
    # Validate the call
    if not game_logic.is_valid_call((n, d), game['last_call'], total_dice):
        response['actions'].append({'error': 'Invalid call - must be higher than previous'})
        return response
    
    game['last_call'] = (n, d)
    response['actions'].append({
        'call_human': game_logic.format_call(n, d)
    })
    
    # AI's turn
    ai_response_call = get_ai_response_move(game)
    
    if ai_response_call == 'lie':
        # AI calls liar
        is_good = game_logic.evaluate_call(game['r_player'], game['r_ai'], game['last_call'])
        
        response['actions'].append({'call_AI': 'lie'})
        response['actions'].append({
            'rolls': f"The rolls were {game['r_player']} and {game['r_ai']}"
        })
        
        if is_good:
            # Call was good, AI wins
            game['wins_AI'] += 1
            game['d_player'] -= 1
            response['actions'].append({
                'result': f"The call {game_logic.format_call(*game['last_call'])} was good!",
                'winner_loser': f"🧑 loses and 🤖 wins!",
                'score': f"Human {game['wins_player']} - {game['wins_AI']} AI"
            })
            
            if game['d_player'] == 0:
                response['actions'].append({'overall_result': "🤖 wins all the rounds!"})
                del games[game_id]
            else:
                new_game = create_new_game(game_id=game_id, order_of_play='n')
                response.update(new_game)
        else:
            # Call was a bluff, human wins
            game['wins_player'] += 1
            game['d_ai'] -= 1
            response['actions'].append({
                'result': f"The call {game_logic.format_call(*game['last_call'])} was a bluff!",
                'winner_loser': f"🧑 wins and 🤖 loses!",
                'score': f"Human {game['wins_player']} - {game['wins_AI']} AI"
            })
            
            if game['d_ai'] == 0:
                response['actions'].append({'overall_result': "🧑 wins all the rounds!"})
                del games[game_id]
            else:
                new_game = create_new_game(game_id=game_id, order_of_play='y')
                response.update(new_game)
    else:
        # AI makes a regular call
        game['last_call'] = ai_response_call
        response['actions'].append({
            'call_AI': game_logic.format_call(*ai_response_call)
        })
        
        # Generate available calls for human's next turn
        available_calls = game_logic.generate_available_calls(ai_response_call, total_dice)
        response[game_id] = {'available_calls': available_calls}
    
    return response


def get_ai_first_move(game):
    """Get AI's first move in the game"""
    total_dice = game['d_player'] + game['d_ai']
    available = game_logic.generate_available_calls(None, total_dice)
    available = [c for c in available if c != 'lie']
    
    prompt = f"""You are playing Liar's Dice. The game has just started.
    
Rules:
- Each player has {game['d_ai']} dice (opponent has {game['d_player']} dice)
- Total dice in play: {total_dice}
- Dice are 6-sided (1-6)
- 1s count as wild/jokers
- Your dice: {game['r_ai']}
- Opponent's dice are hidden

Make your first bid. Choose from these options:
{', '.join(available[:10])}

Respond with ONLY the bid in format "n ds" (e.g., "2 3s" means two threes)."""

    response = get_ai_response(prompt)
    
    if response:
        # Parse AI response
        for call in available:
            if call in response:
                parts = call.split()
                return (int(parts[0]), int(parts[1][0]))
    
    # Fallback: random safe call
    call = random.choice(available[:5])
    parts = call.split()
    return (int(parts[0]), int(parts[1][0]))


def get_ai_response_move(game):
    """Get AI's response to human's call"""
    total_dice = game['d_player'] + game['d_ai']
    available = game_logic.generate_available_calls(game['last_call'], total_dice)
    
    last_call_str = game_logic.format_call(*game['last_call'])
    
    prompt = f"""You are playing Liar's Dice.

Game state:
- Your dice: {game['r_ai']}
- Total dice in play: {total_dice}
- 1s are wild/jokers
- Opponent's last call: {last_call_str}

Your options:
{', '.join(available[:15])}

Analyze:
1. Count how many dice you have that match or are 1s
2. Estimate if the opponent's call is likely true
3. Decide to either raise the bid or call "lie"

Respond with ONLY your choice (e.g., "3 4s" or "lie")."""
    
    response = get_ai_response(prompt)
    
    if response and 'lie' in response.lower():
        return 'lie'
    
    if response:
        for call in available:
            if call in response and call != 'lie':
                parts = call.split()
                return (int(parts[0]), int(parts[1][0]))
    
    # Fallback: decide randomly
    if len(available) > 1 and random.random() < 0.3:
        return 'lie'
    
    # Make a safe call
    safe_calls = [c for c in available if c != 'lie']
    if safe_calls:
        call = random.choice(safe_calls[:3])
        parts = call.split()
        return (int(parts[0]), int(parts[1][0]))
    
    return 'lie'


@app.route("/start_game", methods=['GET'])
def start_game_endpoint():
    """API endpoint to start a new game"""
    order_of_play = request.args.get('order_of_play', 'y')
    response = create_new_game(order_of_play=order_of_play)
    return jsonify(response)


@app.route("/continue_game", methods=['GET'])
def continue_game_endpoint():
    """API endpoint to continue a game"""
    game_id = request.args.get('game_id')
    choice = request.args.get('choice')
    
    if not game_id or not choice:
        return jsonify({'error': 'Missing game_id or choice'}), 400
    
    response = continue_game(game_id=game_id, choice=choice)
    return jsonify(response)


if __name__ == "__main__":
    print(f"Starting Liar's Dice Game Server...")
    print(f"Server running at http://{Config.FLASK_HOST}:{Config.FLASK_PORT}")
    app.run(
        host=Config.FLASK_HOST,
        port=Config.FLASK_PORT,
        debug=Config.DEBUG
    )
