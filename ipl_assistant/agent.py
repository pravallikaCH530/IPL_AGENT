import datetime
from google.adk.agents import Agent

def get_match_state(match_id: str) -> dict:
    """
    Returns mock live match data.
    
    Args:
        match_id (str): The unique identifier for the match.
        
    Returns:
        dict: A dictionary containing live match data, including batting_team, bowling_team, score, wickets, overs, target, and status.
    """
    mock_matches = {
        "m1": {
            "batting_team": "CSK",
            "bowling_team": "MI",
            "score": 150,
            "wickets": 5,
            "overs": 18.0,
            "target": 170
        },
        "m2": {
            "batting_team": "RCB",
            "bowling_team": "KKR",
            "score": 120,
            "wickets": 2,
            "overs": 15.0,
            "target": 200
        }
    }
    
    match = mock_matches.get(match_id)
    if match:
        result = {"status": "success"}
        result.update(match)
        return result
    else:
        return {"status": "error", "message": "Match not found. Try 'm1' or 'm2'."}

def analyze_match_situation(score: int, wickets: int, overs: float, target: int) -> dict:
    """
    Analyzes the current match situation based on score, wickets, overs, and target.
    
    Args:
        score (int): Current score of the batting team.
        wickets (int): Number of wickets lost.
        overs (float): Overs completed (e.g., 18.2 means 18 overs and 2 balls).
        target (int): The target score to win.
        
    Returns:
        dict: A dictionary with the status, human readable explanation, and win probability percentage.
    """
    try:
        runs_required = target - score
        
        overs_completed_int = int(overs)
        balls_in_current_over = int(round((overs - overs_completed_int) * 10))
        balls_remaining = (20 * 6) - ((overs_completed_int * 6) + balls_in_current_over)
        
        wickets_remaining = 10 - wickets
        
        if balls_remaining <= 0 or runs_required <= 0 or wickets_remaining <= 0:
            return {
                "status": "success",
                "analysis": "Match has ended or target already reached.",
                "win_probability": "0% or 100% depending on outcome"
            }
            
        required_run_rate = (runs_required / balls_remaining) * 6
        
        if required_run_rate < 6 and wickets_remaining >= 6:
            situation = "Easy"
            win_prob = 85
        elif 6 <= required_run_rate <= 8 and wickets_remaining >= 5:
            situation = "Balanced"
            win_prob = 50
        elif (8 < required_run_rate <= 10) or wickets_remaining <= 5:
            situation = "Pressure"
            win_prob = 30
        else:
            situation = "Very difficult"
            win_prob = 10
            
        explanation = f"Situation is {situation}. Need {runs_required} runs from {balls_remaining} balls with {wickets_remaining} wickets in hand. Required run rate is {required_run_rate:.2f}."
        
        return {
            "status": "success",
            "analysis": explanation,
            "win_probability": f"{win_prob}%"
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

def suggest_action(context: str) -> dict:
    """
    Provides actionable suggestions based on the context (like fantasy decisions or match momentum).
    
    Args:
        context (str): The specific context or query (e.g., 'fantasy', 'momentum').
        
    Returns:
        dict: A dictionary with the status and the clear actionable suggestion.
    """
    context = context.lower()
    if "fantasy" in context:
        suggestion = "In pressure situations, rely on death bowlers and middle-order anchors as they usually score maximum fantasy points. If it's an 'Easy' situation, prioritize top-order batsmen."
    elif "momentum" in context:
        suggestion = "Momentum is dictated by the required run rate trend. If RRR is rising above 8, the bowling team has the momentum. Chasing teams should look to rotate strike to regain control."
    else:
        suggestion = "Focus on the basics: if required run rate is high, aggressive batting is needed; if wickets are falling, consolidation is key."
        
    return {
        "status": "success",
        "suggestion": suggestion
    }

root_agent = Agent(
    model="gemini-2.5-flash",
    name="ipl_decision_agent",
    description="Provides real-time IPL match insights, pressure analysis, and actionable suggestions.",
    instruction="A friendly assistant that helps users understand IPL match situations. Always use tools to analyze match data and provide concise, clear, and actionable insights.",
    tools=[get_match_state, analyze_match_situation, suggest_action]
)
