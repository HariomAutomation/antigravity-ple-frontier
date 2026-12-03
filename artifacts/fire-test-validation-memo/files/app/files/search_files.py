import os
for root, dirs, files in os.walk('.'):
    for file in files:
        if file.endswith('.pdf') or file.endswith('.docx') or file.endswith('.txt') or file.endswith('.csv'):
            path = os.path.join(root, file)
            try:
                with open(path, 'rb') as f:
                    content = f.read()
                    if b'nine-point' in content or b'uncertainty' in content:
                        print(f"Found keyword in {path}")
            except:
                pass
