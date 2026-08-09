import random

def score_github_repo(leaked_files: list) -> dict:
    """
    Scores the GitHub repository based on leaked files and generates a funny roast.
    """
    score = 100
    
    # Deduct points
    for file in leaked_files:
        if "Severe Critical" in file.get("description", ""):
            score -= 40
        elif file["severity"] == "critical":
            score -= 30
        elif file["severity"] == "high":
            score -= 20
        elif file["severity"] == "medium":
            score -= 10
        elif file["severity"] == "low":
            score -= 5
            
    # Cap score at 0
    score = max(0, score)
    
    # Generate roast
    roast = ""
    if score <= 30:
        roasts = [
            "Your code is so exposed, it's basically an OnlyFans for hackers.",
            "I've seen screen doors on submarines that were more secure than this repository.",
            "Please tell me this is a honeypot. If not, I am so sorry.",
            "You didn't just leave the door unlocked; you took the door off its hinges and baked cookies for the burglars."
        ]
        roast = random.choice(roasts)
    elif score <= 60:
        roasts = [
            "You hid the front door key under the doormat. A script kiddie could probably hack this before breakfast.",
            "This repository has more leaks than a cheap umbrella.",
            "Did you skip the 'Security' chapter of the textbook? Just curious.",
            "Your repository is like a slice of Swiss cheese: full of holes and mostly empty."
        ]
        roast = random.choice(roasts)
    elif score < 100:
        roasts = [
            "Not terrible, but definitely not great. You left a few windows open.",
            "You're almost secure, but 'almost' only counts in horseshoes and hand grenades.",
            "It's like locking your car but leaving the windows rolled down.",
            "A solid effort, but you still leaked some stuff. Back to the drawing board!"
        ]
        roast = random.choice(roasts)
    else:
        roasts = [
            "Wow, okay Mr. Robot. You actually didn't leak anything obvious.",
            "Either you are a cybersecurity god, or my scanner broke. I'll give you the benefit of the doubt.",
            "Nothing leaked! You must have actually read the documentation.",
            "100/100. Boring. I was hoping to find your AWS keys to mine Bitcoin."
        ]
        roast = random.choice(roasts)
        
    return {
        "score": score,
        "roast": roast
    }
