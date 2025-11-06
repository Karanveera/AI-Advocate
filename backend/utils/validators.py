import re
from typing import Dict, List, Tuple


class Validators:
    """Input validation utilities"""
    
    @staticmethod
    def validate_query(query: str) -> Tuple[bool, str]:
        """Validate query input"""
        if not query or not isinstance(query, str):
            return False, "Query must be a non-empty string"
        
        query = query.strip()
        
        if len(query) < 10:
            return False, "Query must be at least 10 characters long"
        
        if len(query) > 5000:
            return False, "Query must not exceed 5000 characters"
        
        # Check for potentially malicious content
        if re.search(r'<script|javascript:|on\w+\s*=', query, re.IGNORECASE):
            return False, "Query contains invalid content"
        
        return True, "Valid"
    
    @staticmethod
    def validate_email(email: str) -> Tuple[bool, str]:
        """Validate email format"""
        if not email:
            return False, "Email is required"
        
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        
        if not re.match(pattern, email):
            return False, "Invalid email format"
        
        return True, "Valid"
    
    @staticmethod
    def validate_username(username: str) -> Tuple[bool, str]:
        """Validate username format"""
        if not username:
            return False, "Username is required"
        
        if len(username) < 3:
            return False, "Username must be at least 3 characters"
        
        if len(username) > 50:
            return False, "Username must not exceed 50 characters"
        
        if not re.match(r'^[a-zA-Z0-9_-]+$', username):
            return False, "Username can only contain letters, numbers, hyphens, and underscores"
        
        return True, "Valid"
    
    @staticmethod
    def validate_category(category: str) -> Tuple[bool, str]:
        """Validate category type"""
        valid_categories = ['legal', 'ethical', 'social', 'general']
        
        if category not in valid_categories:
            return False, f"Category must be one of: {', '.join(valid_categories)}"
        
        return True, "Valid"
    
    @staticmethod
    def validate_json_structure(data: Dict, required_fields: List[str]) -> Tuple[bool, str]:
        """Validate JSON structure has required fields"""
        if not isinstance(data, dict):
            return False, "Data must be a dictionary"
        
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            return False, f"Missing required fields: {', '.join(missing_fields)}"
        
        return True, "Valid"
    
    @staticmethod
    def sanitize_input(text: str) -> str:
        """Sanitize user input"""
        if not text:
            return ""
        
        # Remove potentially dangerous characters
        text = re.sub(r'[<>\"\'%;()&+]', '', text)
        
        # Normalize whitespace
        text = ' '.join(text.split())
        
        return text.strip()
    
    @staticmethod
    def validate_pagination(page: int, limit: int) -> Tuple[bool, str]:
        """Validate pagination parameters"""
        if page < 1:
            return False, "Page must be >= 1"
        
        if limit < 1 or limit > 100:
            return False, "Limit must be between 1 and 100"
        
        return True, "Valid"
