import os
from main import create_app

app = create_app()

# Check template folder
template_dir = app.template_folder
print(f"Template folder: {template_dir}")
print(f"Template folder exists: {os.path.exists(template_dir)}")

# Check if template files exist
templates_needed = ['index.html', 'login.html', 'register.html', 'dashboard.html']
for template in templates_needed:
    template_path = os.path.join(template_dir, template)
    exists = os.path.exists(template_path)
    print(f"{template}: {'✅ EXISTS' if exists else '❌ MISSING'}")

print(f"Current working directory: {os.getcwd()}")
