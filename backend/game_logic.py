import re

class GameLogic:
    """Handles game rules and dice logic for Liar's Dice"""
    
    def __init__(self, sides=6):
        self.SIDES = sides
        self.LIE_ACTION = -1
    
    def parse_choice(self, choice):
        """Convert user choice string to action"""
        if choice == "lie":
            return self.LIE_ACTION
        
        # Extract numbers from choice (e.g., "32" -> 3 twos)
        if len(choice) == 2:
            m = re.match(r"(\d)(\d)", choice)
        elif len(choice) == 3:
            m = re.match(r"(\d{2})(\d)", choice)
        else:
            return None
        
        if not m:
            return None
        
        n, d = map(int, m.groups())
        return (n, d)
    
    def format_call(self, n, d):
        """Format a call as 'n ds' (e.g., '3 2s')"""
        return f"{n} {d}s"
    
    def is_valid_call(self, new_call, last_call, total_dice):
        """Check if a new call is valid (must be higher than last call)"""
        if last_call is None:
            return True
        
        new_n, new_d = new_call
        last_n, last_d = last_call
        
        # Call must have more dice, or same dice with higher value
        if new_n > last_n:
            return True
        elif new_n == last_n and new_d > last_d:
            return True
        
        return False
    
    def evaluate_call(self, player_roll, ai_roll, call):
        """
        Evaluate if a call is true or a bluff
        Returns True if the call is GOOD (that many dice exist)
        Returns False if the call is a BLUFF (not enough dice)
        """
        n, d = call
        
        # Count dice showing the called value (1s are wild/jokers)
        count = 0
        for die in player_roll + ai_roll:
            if die == d or die == 1:  # 1s count as jokers
                count += 1
        
        return count >= n
    
    def generate_available_calls(self, last_call, total_dice):
        """Generate all valid calls after the last call"""
        calls = []
        
        if last_call is None:
            start_n, start_d = 1, 1
        else:
            start_n, start_d = last_call
        
        # Generate all higher calls
        for n in range(start_n, total_dice + 1):
            start_die = start_d + 1 if n == start_n else 1
            for d in range(start_die, self.SIDES + 1):
                calls.append(self.format_call(n, d))
        
        # Add "lie" option
        if last_call is not None:
            calls.append("lie")
        
        return calls
