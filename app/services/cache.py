"""
Simple caching service for Phase 4
"""
import json
import time
from functools import wraps

class SimpleCache:
    """
    Simple in-memory cache for development
    In production, you should use Redis
    """
    
    def __init__(self):
        self._cache = {}
        self._default_timeout = 3600  # 1 hour
    
    def get(self, key):
        """Get value from cache"""
        if key in self._cache:
            data, expiry = self._cache[key]
            if time.time() < expiry:
                return data
            else:
                # Remove expired key
                del self._cache[key]
        return None
    
    def set(self, key, value, timeout=None):
        """Set value in cache"""
        if timeout is None:
            timeout = self._default_timeout
        
        expiry = time.time() + timeout
        self._cache[key] = (value, expiry)
        return True
    
    def delete(self, key):
        """Delete key from cache"""
        if key in self._cache:
            del self._cache[key]
            return True
        return False
    
    def clear(self):
        """Clear all cache"""
        self._cache.clear()
        return True

# Global cache instance
cache = SimpleCache()

def cached(timeout=3600):
    """
    Simple caching decorator
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Create cache key from function name and arguments
            cache_key = f"{func.__name__}:{str(args)}:{str(kwargs)}"
            
            # Try to get from cache
            cached_result = cache.get(cache_key)
            if cached_result is not None:
                return cached_result
            
            # Execute function and cache result
            result = func(*args, **kwargs)
            cache.set(cache_key, result, timeout)
            
            return result
        return wrapper
    return decorator