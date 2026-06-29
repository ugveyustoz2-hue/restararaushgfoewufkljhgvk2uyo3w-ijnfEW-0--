import re

def validate_name(name: str) -> bool:
    if not name:
        return False
    name = name.strip()
    return 2 <= len(name) <= 50

def validate_phone(phone: str) -> str | None:
    """
    Validates and normalizes phone numbers.
    Accepts:
      - +998XXXXXXXXX
      - 998XXXXXXXXX (normalizes to +998...)
      - 90XXXXXXX (normalizes to +99890...)
      - General international numbers starting with '+' followed by 9-15 digits.
    Returns normalized string format or None if invalid.
    """
    if not phone:
        return None
        
    # Remove all spaces, hyphens, and parentheses
    clean_phone = re.sub(r"[\s\-\(\)]", "", phone.strip())
    
    # Check if matches standard Uzbekistan format
    # Local format e.g. 901234567 or 991234567
    if re.match(r"^(90|91|93|94|95|97|98|99|88|33|77|50|20)\d{7}$", clean_phone):
        return f"+998{clean_phone}"
        
    # Uzbekistan format without leading plus e.g. 998901234567
    if re.match(r"^998\d{9}$", clean_phone):
        return f"+{clean_phone}"
        
    # International / Uzbek format with leading plus e.g. +998901234567 or +79998887766
    if re.match(r"^\+\d{9,15}$", clean_phone):
        return clean_phone
        
    # Format without plus but with international digits e.g. 79998887766 (if more than 10 digits)
    if re.match(r"^\d{10,15}$", clean_phone):
        return f"+{clean_phone}"
        
    return None

def validate_email(email: str) -> bool:
    if not email or email == '-':
        return True
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email.strip()))
