import time
from functools import wraps
from typing import Dict, List

# Simple in-memory rate limiter: {identifier: [timestamps]}
rate_limit_store: Dict[str, List[float]] = {}

def rate_limited(limit_per_minute=5):
    """
    A service-agnostic rate limiter.
    The decorated function MUST accept a 'user' keyword argument 
    for rate limiting based on user identity.
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Explicitly require 'user' from kwargs
            user = kwargs.get('user')
            
            # Identify user
            identifier = str(user.id) if user and hasattr(user, 'id') else "anonymous"
            
            now = time.time()
            if identifier not in rate_limit_store:
                rate_limit_store[identifier] = []
            
            # Keep only timestamps within the last minute
            rate_limit_store[identifier] = [t for t in rate_limit_store[identifier] if now - t < 60]
            
            if len(rate_limit_store[identifier]) >= limit_per_minute:
                raise Exception("Rate limit exceeded. Try again later.")
            
            rate_limit_store[identifier].append(now)
            return f(*args, **kwargs)
        return decorated_function
    return decorator
