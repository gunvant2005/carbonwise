from app.main import app

print("All registered routes:")
for route in app.routes:
    print(f"{route.methods} - {route.path}")
