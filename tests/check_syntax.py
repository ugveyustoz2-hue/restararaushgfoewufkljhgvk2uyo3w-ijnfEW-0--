import py_compile
import os

files = []
for root, dirs, filenames in os.walk('.'):
    # venv va tests papkalarini o'tkazib yuboramiz
    dirs[:] = [d for d in dirs if d not in ('venv', '__pycache__', '.git')]
    for f in filenames:
        if f.endswith('.py'):
            files.append(os.path.join(root, f))

print(f"Tekshiriladigan fayllar soni: {len(files)}\n")

errors = []
for filepath in sorted(files):
    try:
        py_compile.compile(filepath, doraise=True)
        print(f"OK: {filepath}")
    except py_compile.PyCompileError as e:
        print(f"XATO: {filepath}\n      {e}")
        errors.append(filepath)

print(f"\n{'='*50}")
if errors:
    print(f"Jami {len(errors)} ta faylda XATO topildi!")
    for e in errors:
        print(f"  - {e}")
else:
    print("Barcha fayllar sintaktik tekshiruvdan muvaffaqiyatli o'tdi!")
    q