import streamlit as st
from optcg_api_client import query_card, NotFoundError
from notion_api_client import NotionClient

st.set_page_config(page_title="OPTCG Card Tool", page_icon="🃏", layout="centered")
st.title("🃏 OPTCG – Añadir cartas OuO")

# Estado para almacenar la carta actual
if "card_data" not in st.session_state:
    st.session_state.card_data = None
if "client" not in st.session_state:
    st.session_state.client = NotionClient()

with st.form("fetch_form", clear_on_submit=False):
    card_id = st.text_input("Ingresa el card_id", placeholder="Ej: OP05-083", help="ID exacto de la carta")
    fetch_btn = st.form_submit_button("Buscar carta")

if fetch_btn:
    if not card_id.strip():
        st.warning("Ingresa un card_id.")
    else:
        with st.spinner("Buscando en OPTCG API..."):
            try:
                st.session_state.card_data = query_card(card_id.strip())
                st.success("Carta cargada!")
            except NotFoundError as e:
                st.session_state.card_data = None
                st.error(str(e))

card = st.session_state.card_data

if card:
    # Encabezado con imagen y título
    cols_top = st.columns([1, 2])
    with cols_top[0]:
        if card.get("cover_url"):
            st.image(card["cover_url"], caption=card.get("Nombre de la Carta", ""), use_container_width=True)
    with cols_top[1]:
        st.subheader(card.get("Nombre de la Carta", ""))
        st.caption(f"Código: {card.get('Código','')}  •  Posición: {card.get('Posición','')}")
        st.caption(f"ColorDeck: {', '.join(card.get('ColorDeck', [])) or '-'}")

    # Bloque de solo lectura (todo lo que NO se edita)
    with st.expander("Detalles de la carta", expanded=True):
        readonly_items = {
            k: v for k, v in card.items()
            if k not in {"Español", "English", "Cantidad"}
        }
        # Mostrar claves/valores de forma limpia
        for k, v in readonly_items.items():
            if k in {"cover_url"}:
                continue
            st.markdown(f"**{k}:** {v if v != '' else '-'}")

    # Formulario de edición
    st.divider()
    st.subheader("Editar descripciones y cantidad")
    with st.form("edit_form"):
        cantidad = st.number_input(
            "Cantidad",
            min_value=1,
            max_value=999,
            value=int(card.get("Cantidad", 1)) if isinstance(card.get("Cantidad"), int) else 1,
            step=1
        )
        english = st.text_area(
            "English",
            value=card.get("English", "") or "",
            height=150,
            help="Texto en inglés"
        )
        spanish = st.text_area(
            "Español",
            value=card.get("Español", "") or "",
            height=150,
            help="Texto en español"
        )

        submit_edit = st.form_submit_button("Enviar carta a Notion")

    if submit_edit:
        # Construir nuevo diccionario
        new_card = dict(card)
        new_card["Cantidad"] = int(cantidad)
        new_card["English"] = english
        new_card["Español"] = spanish

        try:
            with st.spinner("Enviando carta..."):
                st.session_state.client.add_card(new_card)
            st.success("¡Carta añadida con éxito!")
            # Actualizar en sesión para reflejar cambios
            st.session_state.card_data = new_card
        except Exception as e:
            st.error(f"Ocurrió un error al añadir la carta: {e}")

    # Vista rápida del diccionario final
    st.divider()
    st.caption("Vista de la carta:")
    st.json(st.session_state.card_data, expanded=False)

# Sugerencia mínima de uso
st.markdown(
    "<small>Tip: pega un card_id válido (p. ej., OP05-083). Edita Español/English/Cantidad y presiona "
    "<em>Enviar a Notion</em>.</small>",
    unsafe_allow_html=True
)