from notion_client import Client
from config import NOTION_API_KEY, DB_ID
from optcg_api_client import query_card


class NotionClient:
    def __init__(self):
        self.client = Client(auth=NOTION_API_KEY)
        self.db_id = DB_ID
    
    @staticmethod
    def _to_int(x):
        try:
            return int(float(x))
        except (TypeError, ValueError):
            return None
    
    @staticmethod
    def _to_float(x):
        try:
            return float(x)
        except (TypeError, ValueError):
            return None

    def build_properties(self, card: dict) -> dict:
        """
        card: salida de response_to_dict(response) tal cual la tienes.
        Convierte tipos y arma el payload válido para Notion.
        """
        nombre = (card.get("Nombre de la Carta") or "").strip()
        if not nombre:
            # Notion requiere algo en el título; si viene vacío usa el Código como fallback
            nombre = (card.get("Código") or "Sin nombre")

        return {
            "Nombre de la Carta": {
                "title": [{"text": {"content": nombre}}]
            },
            "Cantidad": {"number": self._to_int(card.get("Cantidad"))},
            "ColorDeck": {
                "multi_select": [{"name": c} for c in (card.get("ColorDeck") or [])]
            },
            "Código": {
                "rich_text": (
                    [{"text": {"content": card["Código"]}}]
                    if card.get("Código") else []
                )
            },
            "Don!": {"number": self._to_int(card.get("Don!"))},
            "Poder": {"number": self._to_int(card.get("Poder"))},
            "Posición": {
                "select": ({"name": card["Posición"]} if card.get("Posición") else None)
            },
            "Valor Estimado": {"number": self._to_float(card.get("Valor estimado"))},
        }
    
    def retrieve_card(self, card_id: str):
        """
        Serach for an specific card on the notion db
        """
        filter={
            "property": "Código",
            "rich_text": {
                "equals": card_id
            }
        }
        response = self.client.data_sources.query(data_source_id = self.db_id, filter=filter)
        print(response)
        if len(response["results"]) == 0:
            return
        else:
            return
        
    def add_card(self, properties_dict):
        
        properties = self.build_properties(properties_dict)
        cover = (
            {"type": "external", "external": {"url": properties_dict["cover_url"]}}
            if properties_dict.get("cover_url")
            else None
        )
        new_page = self.client.pages.create(
            parent={"data_source_id": self.db_id},
            properties=properties,
            cover=cover
        )
        self.add_description(new_page["id"], properties_dict.get("English"), properties_dict.get("Español"))
        
    
    def add_description(self, page_id: str, description_en: str, description_es: str):
        children = [
            {
                "object": "block",
                "type": "heading_2",
                "heading_2": {
                    "rich_text": [{"type": "text", "text": {"content": "Descripción:"}}],
                },
            },
            {
                "object": "block",
                "type": "column_list",
                "column_list": {
                    "children": [
                        {
                            "object": "block",
                            "type": "column",
                            "column": {
                                "children": [
                                    {
                                        "object": "block",
                                        "type": "heading_3",
                                        "heading_3": {
                                            "rich_text": [{"type": "text", "text": {"content": "English"}}]
                                        },
                                    },
                                    {
                                        "object": "block",
                                        "type": "paragraph",
                                        "paragraph": {
                                            "rich_text": [{"type": "text", "text": {"content": description_en}}]
                                        },
                                    },
                                ]
                            },
                        },
                        {
                            "object": "block",
                            "type": "column",
                            "column": {
                                "children": [
                                    {
                                        "object": "block",
                                        "type": "heading_3",
                                        "heading_3": {
                                            "rich_text": [{"type": "text", "text": {"content": "Español"}}]
                                        },
                                    },
                                    {
                                        "object": "block",
                                        "type": "paragraph",
                                        "paragraph": {
                                            "rich_text": [{"type": "text", "text": {"content": description_es}}]
                                        },
                                    },
                                ]
                            },
                        },
                    ]
                },
            },
        ]
            
        self.client.blocks.children.append(
            block_id=page_id,
            children=children
        )

def main():
    client = NotionClient()
    
    page, english,  = client.add_card("EB01-048")    
    
if __name__ == "__main__":
    main()