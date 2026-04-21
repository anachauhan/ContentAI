import traceback
from dotenv import load_dotenv
load_dotenv()
from services.generator import generate_all_content
try:
    print(generate_all_content('AI'))
except Exception as e:
    print('ERROR:', repr(e))
    traceback.print_exc()
