import re
from utils.validators import validate_phone

def parse_vcard_stream(stream_str: str) -> list[dict]:
    """
    Parses a string content of a vCard file (.vcf) and returns a list of dictionaries.
    Each dictionary represents a contact:
    {
       'first_name': str,
       'last_name': str,
       'phone': str,
       'email': str,
       'note': str,
       'group_name': str
    }
    """
    contacts = []
    current_contact = {}
    in_vcard = False
    
    # Split text by lines, clean up carriage returns
    lines = [line.strip() for line in stream_str.split("\n")]
    
    for line in lines:
        if not line:
            continue
            
        if line.upper().startswith("BEGIN:VCARD"):
            in_vcard = True
            current_contact = {
                "first_name": "",
                "last_name": "",
                "phone": "",
                "email": "",
                "note": "",
                "group_name": "Umumiy"
            }
            continue
            
        if not in_vcard:
            continue
            
        if line.upper().startswith("END:VCARD"):
            in_vcard = False
            # Check if contact is valid (must have at least first_name and a phone)
            if not current_contact["first_name"] and current_contact["last_name"]:
                current_contact["first_name"] = current_contact["last_name"]
                current_contact["last_name"] = ""
                
            norm_phone = validate_phone(current_contact["phone"])
            if current_contact["first_name"] and norm_phone:
                current_contact["phone"] = norm_phone
                contacts.append(current_contact)
            continue
            
        # Parse fields
        # Note: fields can contain parameter list separated by semicolons, e.g. TEL;TYPE=CELL:value
        parts = line.split(":", 1)
        if len(parts) < 2:
            continue
            
        key_part, val = parts[0], parts[1].strip()
        key = key_part.split(";")[0].upper()
        
        if key == "FN":
            # Only use FN if first_name is not set yet
            if not current_contact["first_name"]:
                current_contact["first_name"] = val
                
        elif key == "N":
            # Structure: LastName;FirstName;MiddleName;...
            name_parts = val.split(";")
            if len(name_parts) > 1 and name_parts[1].strip():
                current_contact["first_name"] = name_parts[1].strip()
            if len(name_parts) > 0 and name_parts[0].strip():
                current_contact["last_name"] = name_parts[0].strip()
                
        elif key == "TEL":
            # Extract numbers only (clean up special characters later)
            current_contact["phone"] = val
            
        elif key == "EMAIL":
            current_contact["email"] = val
            
        elif key == "NOTE":
            # Replace escaped newlines
            current_contact["note"] = val.replace("\\n", "\n").replace("\\,", ",")
            
        elif key == "CATEGORIES":
            # Use categories as the contact group name
            current_contact["group_name"] = val.split(",")[0].strip() or "Umumiy"
            
    return contacts
