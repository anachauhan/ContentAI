from dotenv import load_dotenv
load_dotenv()
from services.generator import generate_all_content
try:
    content = generate_all_content("The future of AI")
    print(content)
except Exception as e:
    print(f"Final exception: {e}")
