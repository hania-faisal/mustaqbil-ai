# In-memory recommendation store
_recommendations = []

def save_recommendations(data):
    global _recommendations
    _recommendations = data

def get_recommendations():
    global _recommendations
    return _recommendations

def clear_recommendations():
    global _recommendations
    _recommendations = []
