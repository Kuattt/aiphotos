import os
import base64
import pathlib
from io import BytesIO
from datetime import datetime
from PIL import Image
from dotenv import load_dotenv
import openai
import requests

load_dotenv()
openai.api_key = os.environ.get("API_KEY")

DEFAULT_PROMPT = "Runny on a horse, holding a lollipop, on a foggy meadow with daffodils"
OUTPUT_DIR = pathlib.Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)

HELP_TEXT = """
/help — показать список команд
/exit — выйти из программы
/reset — сброс промпта на дефолтный
"""

def save_png_from_b64(b64_str: str, path: pathlib.Path):
    img_bytes = base64.b64decode(b64_str)
    Image.open(BytesIO(img_bytes)).save(path, format="PNG")

def generate_image(prompt: str) -> pathlib.Path:
    """Генерирует изображение и возвращает путь к файлу"""
    resp = openai.images.generate(
        model="gpt-image-1",
        prompt=prompt,
        size="1024x1024",
        n=1
    )

    image_data = resp.data[0]


    safe_prompt = "".join(c if c.isalnum() else "_" for c in prompt[:20])
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = OUTPUT_DIR / f"{safe_prompt}_{timestamp}.png"

    if hasattr(image_data, "b64_json") and image_data.b64_json:
        save_png_from_b64(image_data.b64_json, out_path)
    elif hasattr(image_data, "url") and image_data.url:
        png = requests.get(image_data.url, timeout=60).content
        out_path.write_bytes(png)
    else:
        raise ValueError(f"Неожиданный формат ответа: {resp}")

    return out_path

def main():
    print("💡 Введите промпт для генерации изображения или команду (/help для справки).")

    while True:
        user_input = input("> ").strip()

        if not user_input:
            prompt = DEFAULT_PROMPT
        else:
            prompt = user_input


        if prompt.startswith("/"):
            if prompt == "/exit":
                print("Выход из программы.")
                break
            elif prompt == "/help":
                print(HELP_TEXT)
                continue
            elif prompt == "/reset":
                print("Сброс промпта на дефолтный.")
                continue
            else:
                print("Неизвестная команда. Введите /help для списка.")
                continue

        try:
            out_file = generate_image(prompt)
            print(f"✅ Промпт: {prompt}")
            print(f"💾 Сохранено изображение: {out_file.resolve()}")
            Image.open(out_file).show()
        except Exception as e:
            print(f"❌ Ошибка генерации изображения: {e}")

if __name__ == "__main__":
    main()