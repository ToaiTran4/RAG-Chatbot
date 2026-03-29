print("FILE START")

import google.generativeai as genai
from app.core.config import settings

def main():
    print("INSIDE MAIN")

    print("KEY:", settings.GOOGLE_API_KEY)

    if not settings.GOOGLE_API_KEY:
        print("Lỗi: GOOGLE_API_KEY trống trong .env")
        return

    try:
        genai.configure(api_key=settings.GOOGLE_API_KEY)
        
        print("--- Danh sách các Model khả dụng ---")
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(f"Model: {m.name}")
       
    except Exception as e:
        print(f"Lỗi khi kết nối Google AI: {str(e)}")

if __name__ == "__main__":
    print("RUN MAIN")
    main()
