import os

MODULES_DIR = '/root/kalidemon/modules/'

def has_main_function(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    return 'def main(' in content

def add_main_function(file_path):
    main_func = """

def main():
    print(f"Moduł '{os.path.basename(file_path)}' uruchomiony.")
    print("Brak implementacji main().")
"""
    with open(file_path, 'a', encoding='utf-8') as f:
        f.write(main_func)

def main():
    files = [f for f in os.listdir(MODULES_DIR) if f.endswith('.py')]
    for file in files:
        path = os.path.join(MODULES_DIR, file)
        if has_main_function(path):
            print(f"[OK] {file} już ma funkcję main()")
        else:
            add_main_function(path)
            print(f"[FIXED] Dopisana funkcja main() do {file}")

if __name__ == '__main__':
    main()

