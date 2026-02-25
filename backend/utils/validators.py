import re

class InputValidator:
    @staticmethod
    def validate_message(message, max_length=1000):
        """Validate user input"""
        if not message:
            return False, "Message cannot be empty."
        
        if not isinstance(message, str):
            return False, "Message must be a string."
        
        message = message.strip()
        
        if len(message) == 0:
            return False, "Message cannot be empty."
        
        if len(message) > max_length:
            return False, f"Message too long. Maximum {max_length} characters."
        
        # Check for only special characters
        if re.match(r'^[^\w]+$', message):
            return False, "Please enter a meaningful message."
        
        return True, message
    
    @staticmethod
    def sanitize_input(text):
        """Sanitize input to prevent XSS"""
        text = text.replace('<', '&lt;')
        text = text.replace('>', '&gt;')
        text = text.replace('"', '&quot;')
        text = text.replace("'", '&#39;')
        return text