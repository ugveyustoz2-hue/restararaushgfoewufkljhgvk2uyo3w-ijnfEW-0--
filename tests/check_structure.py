import os

required_dirs = ['database', 'handlers', 'middlewares', 'keyboards', 'states', 'utils', 'exports', 'logs']
required_inits = ['database', 'handlers', 'middlewares', 'keyboards', 'states', 'utils']

print("=== Papkalar tekshiruvi ===")
for d in required_dirs:
    exists = os.path.isdir(d)
    status = "OK" if exists else "YOQ"
    print(f"  {status}: {d}/")
    if not exists:
        os.makedirs(d, exist_ok=True)
        print(f"       -> Avtomatik yaratildi!")

print()
print("=== __init__.py tekshiruvi ===")
for d in required_inits:
    init_path = os.path.join(d, '__init__.py')
    exists = os.path.isfile(init_path)
    status = "OK" if exists else "YOQ"
    print(f"  {status}: {init_path}")
    if not exists:
        with open(init_path, 'w') as f:
            f.write("# auto-generated\n")
        print(f"       -> Avtomatik yaratildi!")

print()
print("=== .env fayli tekshiruvi ===")
env_exists = os.path.isfile('.env')
status = "OK" if env_exists else "YOQ"
print(f"  {status}: .env")

print()
print("=== .gitignore tekshiruvi ===")
gi_exists = os.path.isfile('.gitignore')
status = "OK" if gi_exists else "YOQ"
print(f"  {status}: .gitignore")
if not gi_exists:
    with open('.gitignore', 'w') as f:
        f.write(".env\nvenv/\n__pycache__/\n*.pyc\ndatabase/*.db\nlogs/\nexports/\n")
    print("       -> .gitignore avtomatik yaratildi!")

print()
print("=== Natija ===")
print("Tuzilma tekshiruvi yakunlandi!")
