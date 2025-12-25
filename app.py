import streamlit as st
from PIL import Image
import os
from dotenv import load_dotenv
from analyzer import InstagramProfileAnalyzer, analyze_from_screenshot
from scraper import InstagramScraper, format_profile_for_display

load_dotenv()

# Configurazione pagina
st.set_page_config(
    page_title="Instagram Profile Analyzer",
    page_icon="🔍",
    layout="wide"
)

# CSS personalizzato
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        padding: 1rem;
        background: linear-gradient(90deg, #833AB4, #FD1D1D, #F77737);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 2rem;
    }
    .profile-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 15px;
        padding: 1.5rem;
        color: white;
        margin: 1rem 0;
    }
    .profile-stats {
        display: flex;
        justify-content: space-around;
        margin-top: 1rem;
    }
    .stat-item {
        text-align: center;
    }
    .disclaimer {
        background-color: #fff3cd;
        border: 1px solid #ffc107;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #28a745;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<h1 class="main-header">Instagram Profile Analyzer</h1>', unsafe_allow_html=True)
st.markdown("**Analizza profili Instagram e genera profili psicologici con l'AI**")

# Sidebar per configurazione
with st.sidebar:
    st.header("Configurazione")

    api_key = st.text_input(
        "Gemini API Key",
        type="password",
        value=os.getenv("GEMINI_API_KEY", ""),
        help="Inserisci la tua API key di Google Gemini"
    )

    st.divider()

    st.markdown("""
    ### Come ottenere l'API Key
    1. Vai su [Google AI Studio](https://makersuite.google.com/app/apikey)
    2. Crea una nuova API key
    3. Incollala qui sopra
    """)

    st.divider()

    st.markdown("""
    ### Disclaimer
    Questa analisi e' puramente speculativa e a scopo dimostrativo.
    Non deve essere usata per prendere decisioni importanti su persone reali.
    """)

# Verifica API key
if not api_key:
    st.warning("Inserisci la tua Gemini API Key nella sidebar per iniziare.")
    st.stop()

# Tab per diversi metodi di input
tab1, tab2, tab3 = st.tabs(["Da Link Instagram", "Inserimento Manuale", "Screenshot"])

with tab1:
    st.subheader("Analizza da Link Instagram")
    st.markdown("Incolla il link del profilo e l'app recuperera' automaticamente tutte le informazioni.")

    profile_url = st.text_input(
        "Link del profilo Instagram",
        placeholder="https://instagram.com/username",
        key="auto_url"
    )

    if st.button("Recupera e Analizza", type="primary", use_container_width=True, key="auto_analyze"):
        if not profile_url:
            st.error("Inserisci un link di Instagram valido.")
        else:
            # Step 1: Recupera dati
            with st.spinner("Recuperando dati del profilo da Instagram..."):
                try:
                    scraper = InstagramScraper()
                    profile_data = scraper.get_profile_data(profile_url)

                    st.success("Dati del profilo recuperati!")

                    # Mostra info profilo
                    col1, col2 = st.columns([1, 2])

                    with col1:
                        if profile_data.get('profile_pic_url'):
                            st.image(profile_data['profile_pic_url'], width=150)

                    with col2:
                        st.markdown(f"### @{profile_data['username']}")
                        if profile_data.get('full_name'):
                            st.markdown(f"**{profile_data['full_name']}**")
                        if profile_data.get('bio'):
                            st.markdown(f"_{profile_data['bio']}_")

                        metrics_col1, metrics_col2, metrics_col3 = st.columns(3)
                        with metrics_col1:
                            st.metric("Follower", f"{profile_data['followers']:,}")
                        with metrics_col2:
                            st.metric("Following", f"{profile_data['following']:,}")
                        with metrics_col3:
                            st.metric("Post", f"{profile_data['posts_count']:,}")

                    if profile_data.get('is_private'):
                        st.warning("Questo profilo e' privato. L'analisi sara' basata solo su bio e statistiche.")

                    if profile_data.get('is_verified'):
                        st.info("Profilo verificato")

                except ValueError as e:
                    st.error(f"Errore: {str(e)}")
                    profile_data = None
                except PermissionError as e:
                    st.error(f"Errore: {str(e)}")
                    profile_data = None
                except ConnectionError as e:
                    st.error(f"Errore di connessione: {str(e)}")
                    profile_data = None
                except Exception as e:
                    st.error(f"Errore imprevisto: {str(e)}")
                    profile_data = None

            # Step 2: Analizza con Gemini
            if profile_data:
                st.divider()
                with st.spinner("Analizzando il profilo con Gemini AI..."):
                    try:
                        analyzer = InstagramProfileAnalyzer(api_key)

                        # Prepara dati per l'analisi
                        analysis_data = {
                            'username': profile_data['username'],
                            'bio': profile_data.get('bio', ''),
                            'posts_descriptions': profile_data.get('posts_descriptions', ''),
                            'followers': str(profile_data['followers']),
                            'following': str(profile_data['following']),
                            'full_name': profile_data.get('full_name', ''),
                            'is_verified': profile_data.get('is_verified', False),
                            'is_private': profile_data.get('is_private', False),
                            'business_category': profile_data.get('business_category', '')
                        }

                        result = analyzer.analyze_profile(analysis_data)

                        st.success("Analisi psicologica completata!")

                        # Disclaimer
                        st.markdown("""
                        <div class="disclaimer">
                        <strong>Nota:</strong> Questa analisi e' generata da AI ed e' puramente speculativa.
                        Non costituisce una valutazione psicologica professionale.
                        </div>
                        """, unsafe_allow_html=True)

                        # Analisi completa
                        st.markdown(result['analysis'])

                    except Exception as e:
                        st.error(f"Errore durante l'analisi AI: {str(e)}")

with tab2:
    st.subheader("Inserisci i dati del profilo manualmente")

    col1, col2 = st.columns(2)

    with col1:
        manual_url = st.text_input(
            "Link del profilo Instagram",
            placeholder="https://instagram.com/username",
            key="manual_url"
        )

        username = st.text_input(
            "Username",
            placeholder="@username"
        )

        bio = st.text_area(
            "Bio del profilo",
            placeholder="Incolla qui la bio del profilo...",
            height=100
        )

    with col2:
        followers = st.text_input("Numero di Follower", placeholder="es. 10.5K")
        following = st.text_input("Numero di Following", placeholder="es. 500")

        posts_desc = st.text_area(
            "Descrizione dei contenuti/post",
            placeholder="Descrivi brevemente i tipi di contenuti pubblicati, temi ricorrenti, stile delle foto, ecc...",
            height=150
        )

    if st.button("Analizza Profilo", type="primary", use_container_width=True, key="manual_analyze"):
        if not username and not bio and not posts_desc:
            st.error("Inserisci almeno alcuni dati del profilo da analizzare.")
        else:
            with st.spinner("Analizzando il profilo con Gemini AI..."):
                try:
                    analyzer = InstagramProfileAnalyzer(api_key)

                    profile_data = {
                        'username': username,
                        'bio': bio,
                        'posts_descriptions': posts_desc,
                        'followers': followers,
                        'following': following,
                        'url': manual_url
                    }

                    result = analyzer.analyze_profile(profile_data)

                    st.success("Analisi completata!")

                    # Mostra risultati
                    st.divider()
                    st.subheader(f"Profilo Psicologico: {username or 'Utente'}")

                    # Disclaimer
                    st.markdown("""
                    <div class="disclaimer">
                    <strong>Nota:</strong> Questa analisi e' generata da AI ed e' puramente speculativa.
                    Non costituisce una valutazione psicologica professionale.
                    </div>
                    """, unsafe_allow_html=True)

                    # Analisi completa
                    st.markdown(result['analysis'])

                except Exception as e:
                    st.error(f"Errore durante l'analisi: {str(e)}")

with tab3:
    st.subheader("Carica uno screenshot del profilo")

    uploaded_file = st.file_uploader(
        "Carica uno screenshot del profilo Instagram",
        type=['png', 'jpg', 'jpeg'],
        help="Carica uno screenshot della pagina del profilo"
    )

    if uploaded_file:
        image = Image.open(uploaded_file)

        col1, col2 = st.columns([1, 1])

        with col1:
            st.image(image, caption="Screenshot caricato", use_container_width=True)

        with col2:
            if st.button("Analizza Screenshot", type="primary", use_container_width=True):
                with st.spinner("Analizzando lo screenshot con Gemini Vision..."):
                    try:
                        result = analyze_from_screenshot(api_key, image)

                        st.success("Analisi completata!")

                    except Exception as e:
                        st.error(f"Errore durante l'analisi: {str(e)}")
                        result = None

                if result:
                    st.divider()
                    st.subheader("Profilo Psicologico")

                    st.markdown("""
                    <div class="disclaimer">
                    <strong>Nota:</strong> Questa analisi e' generata da AI ed e' puramente speculativa.
                    Non costituisce una valutazione psicologica professionale.
                    </div>
                    """, unsafe_allow_html=True)

                    st.markdown(result['analysis'])

# Footer
st.divider()
st.markdown("""
<div style="text-align: center; color: #888; font-size: 0.8rem;">
    Creato con Streamlit e Google Gemini AI<br>
    Solo a scopo dimostrativo ed educativo
</div>
""", unsafe_allow_html=True)
