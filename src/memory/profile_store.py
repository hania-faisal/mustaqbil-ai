# In-memory profile store
_profile = None

def save_profile(profile):
    global _profile
    _profile = profile

def get_profile():
    global _profile
    return _profile

def clear_profile():
    global _profile
    _profile = None

def has_profile():
    global _profile
    return _profile is not None
