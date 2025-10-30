import requests
from openai import OpenAI
from config import OPENAI_API_KEY
openai_client = OpenAI(api_key=OPENAI_API_KEY)

class NotFoundError(Exception):
    pass

def translate_openai(text: str) -> str:
    prompt = (
        f"Traduce al español de forma fiel y natural. "
        f"Devuelve solo el texto plano, traducido, sin explicaciones y sin formato markdown SOLO LA TRADUCCIÓN\n\n No elimines ni traduzcas las partes entre corchetes o entre llaves, son palabras clave necesarias en la descripción"
        f"---\n{text}\n---"
    )
    resp = openai_client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0.2,
        messages=[
            {"role": "system", "content": "Eres un traductor profesional."},
            {"role": "user", "content": prompt},
        ],
    )
    return resp.choices[0].message.content.strip()
    
    
def response_to_dict(response: dict) -> dict:
    get_colors = lambda x: x.split(" ")
    return {
        "Nombre de la Carta": response["card_name"],
        "Cantidad": 1,
        "ColorDeck": get_colors(response["card_color"]),
        "Código": response["card_set_id"],
        "Don!": response["card_cost"],
        "Poder": response["card_power"],
        "Posición": response["card_type"],
        "Valor estimado": response["market_price"],
        "cover_url": response["card_image"],
        "English": response["card_text"],
        "Español": translate_openai(response["card_text"])
    }

def query_card(card_id: str) -> dict:
    response = requests.get('https://optcgapi.com/api/sets/card/{card_id}/'.format(card_id=card_id))
    if response.status_code == 404:
        raise NotFoundError("Card not found in OPTCG API") 
    return response_to_dict(response.json()[0])

if __name__ == "__main__":
    test = query_card("OP06-022")