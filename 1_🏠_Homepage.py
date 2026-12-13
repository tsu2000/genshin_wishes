import streamlit as st

from pathlib import Path

from streamlit_extras.badges import badge

IMAGES = Path(__file__).resolve().parent / 'images'

def main():
    col1, col2, col3 = st.columns([0.045, 0.27, 0.035])
    
    with col1:
        st.image(str(IMAGES / 'Genshin_Impact.png'))

    with col2:
        st.title('Genshin Impact WishStats')

    with col3:
        badge(type = 'github', name = 'tsu2000/genshin_wishes', url = 'https://github.com/tsu2000/genshin_wishes')

    st.markdown("### 🏠 Visualising Genshin Impact's Wish & Pity System")
    st.markdown("An interactive Streamlit app that explores the drop rates and pity mechanics behind Genshin Impact's wish system. Use the sidebar to get started.")

    st.image(str(IMAGES / 'wish.png'))

    st.markdown('---')

    st.markdown('#### Current Features:')
    st.markdown('- 🎲 **5★ Wish System Overview**: Data visualisations and statistical explanations behind wishing and the pity system probability rates in Genshin Impact (for 5★ items/characters).')
    st.markdown('- 🕹️ **Drop Rate Simulator**: Input your wish history to simulate expected outcomes based on pity count, banner type, and number of pulls.')

    st.markdown('---')

    st.markdown('***Disclaimer**: This app is not affiliated with HoYoVerse or Genshin Impact. All figures are theoretical estimates. For a more detailed insight into your own personal wish history, please visit [**Wish Counter**](https://paimon.moe/wish).*')

if __name__ == "__main__":
    st.set_page_config(page_title = 'Genshin Impact WishStats', page_icon = 'images/favicon.ico')
    main()
