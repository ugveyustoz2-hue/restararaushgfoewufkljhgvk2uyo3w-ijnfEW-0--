import csv
import io
from openpyxl import Workbook

def export_contacts_csv(contacts: list[dict]) -> io.BytesIO:
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=[
        "first_name", "last_name", "phone", "email", "note", "group_name", "created_at"
    ])
    writer.writeheader()
    for c in contacts:
        writer.writerow({
            "first_name": c.get("first_name", ""),
            "last_name": c.get("last_name", "") or "",
            "phone": c.get("phone", ""),
            "email": c.get("email", "") or "",
            "note": c.get("note", "") or "",
            "group_name": c.get("group_name", "Umumiy"),
            "created_at": c.get("created_at", "")
        })
    output.seek(0)
    # Output with BOM for Excel compatibility
    return io.BytesIO(output.read().encode("utf-8-sig"))

def export_contacts_xlsx(contacts: list[dict]) -> io.BytesIO:
    wb = Workbook()
    ws = wb.active
    ws.title = "Contacts"
    
    # Headers
    headers = ["First Name", "Last Name", "Phone", "Email", "Note", "Group", "Created At"]
    ws.append(headers)
    
    for c in contacts:
        ws.append([
            c.get("first_name", ""),
            c.get("last_name", "") or "",
            c.get("phone", ""),
            c.get("email", "") or "",
            c.get("note", "") or "",
            c.get("group_name", "Umumiy"),
            c.get("created_at", "")
        ])
        
    out_buf = io.BytesIO()
    wb.save(out_buf)
    out_buf.seek(0)
    return out_buf

def export_contacts_vcard(contacts: list[dict]) -> io.BytesIO:
    """
    Generates standard vCard (.vcf) formatted bytes for a list of contacts.
    """
    vcard_str = ""
    for c in contacts:
        fn = c.get("first_name", "")
        ln = c.get("last_name", "") or ""
        phone = c.get("phone", "")
        email = c.get("email", "") or ""
        note = c.get("note", "") or ""
        group = c.get("group_name", "Umumiy")
        
        vcard_str += "BEGIN:VCARD\n"
        vcard_str += "VERSION:3.0\n"
        vcard_str += f"N:{ln};{fn};;;\n"
        vcard_str += f"FN:{fn} {ln}\n"
        vcard_str += f"TEL;TYPE=CELL:{phone}\n"
        if email:
            vcard_str += f"EMAIL;TYPE=INTERNET:{email}\n"
        if note:
            vcard_str += f"NOTE:{note}\n"
        vcard_str += f"CATEGORIES:{group}\n"
        vcard_str += "END:VCARD\n"
        
    return io.BytesIO(vcard_str.encode("utf-8"))
