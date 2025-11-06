import os

# Define directories that need __init__.py
directories = [
    'models',
    'services',
    'routes',
    'utils',
    'tests'
]

# Content for each __init__.py
init_contents = {
    'models': '"""Models package"""\n',
    'services': '"""Services package"""\n',
    'routes': '"""Routes package"""\n',
    'utils': '"""Utilities package"""\n',
    'tests': '"""Tests package"""\n'
}

# Create __init__.py files
for directory in directories:
    init_file = os.path.join(directory, '__init__.py')
    
    # Create directory if it doesn't exist
    os.makedirs(directory, exist_ok=True)
    
    # Create __init__.py file
    with open(init_file, 'w') as f:
        f.write(init_contents.get(directory, ''))
    
    print(f"✅ Created: {init_file}")

print("\n" + "="*50)
print("✅ All __init__.py files created successfully!")
print("="*50)
print("\nYou can now run: python app.py")
