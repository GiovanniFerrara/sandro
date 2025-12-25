import google.generativeai as genai
from PIL import Image
import io
import base64


class InstagramProfileAnalyzer:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-3-pro-preview')

    def analyze_profile(self, profile_data: dict, images: list = None) -> dict:
        """
        Analizza un profilo Instagram e genera un profilo psicologico.

        Args:
            profile_data: dizionario con username, bio, posts_descriptions
            images: lista di immagini PIL (screenshot del profilo)

        Returns:
            dizionario con l'analisi psicologica
        """
        prompt = self._build_prompt(profile_data)

        content = [prompt]

        # Aggiungi immagini se presenti
        if images:
            for img in images:
                content.append(img)

        response = self.model.generate_content(content)

        return self._parse_response(response.text)

    def _build_prompt(self, profile_data: dict) -> str:
        username = profile_data.get('username', 'N/A')
        bio = profile_data.get('bio', '')
        posts = profile_data.get('posts_descriptions', '')
        followers = profile_data.get('followers', 'N/A')
        following = profile_data.get('following', 'N/A')

        prompt = f"""Sei uno psicologo esperto in analisi comportamentale e social media.
Analizza il seguente profilo Instagram e crea un profilo psicologico dettagliato.

DATI DEL PROFILO:
- Username: {username}
- Bio: {bio}
- Follower: {followers}
- Following: {following}
- Descrizione dei post/contenuti: {posts}

ANALISI RICHIESTA:
Fornisci un'analisi strutturata nei seguenti punti:

1. **TRATTI DI PERSONALITÀ**
   - Identifica i principali tratti di personalità basandoti sui Big Five (Apertura, Coscienziosità, Estroversione, Amabilità, Stabilità emotiva)

2. **VALORI E INTERESSI**
   - Quali sono i valori che sembrano guidare questa persona?
   - Quali interessi emergono dal profilo?

3. **STILE DI COMUNICAZIONE**
   - Come comunica questa persona?
   - Che tipo di immagine vuole proiettare?

4. **BISOGNI PSICOLOGICI**
   - Quali bisogni psicologici sembrano emergere (appartenenza, riconoscimento, autostima, ecc.)?

5. **DINAMICHE RELAZIONALI**
   - Come potrebbe relazionarsi con gli altri?
   - Che tipo di relazioni cerca?

6. **PUNTI DI FORZA E VULNERABILITÀ**
   - Quali risorse personali emergono?
   - Quali potrebbero essere le aree di vulnerabilità?

7. **POSSIBILI TRAUMI**
   - Quali esperienze traumatiche potrebbero aver influenzato questa persona?
   - Ci sono segnali di ferite emotive non elaborate?
   - Quali meccanismi di difesa sembrano emergere?

8. **STILE DI ATTACCAMENTO**
   - Quale stile di attaccamento sembra prevalere (Sicuro, Ansioso-Preoccupato, Evitante-Dismissivo, Disorganizzato)?
   - Come si manifesta nelle relazioni e nella comunicazione online?
   - Quali pattern relazionali emergono?

9. **TIPO PSICOLOGICO**
   - Tipologia MBTI probabile (es. INTJ, ENFP, ecc.)
   - Enneagramma: tipo principale e possibile ala
   - Funzioni cognitive dominanti

10. **SINTESI**
   - Un breve riassunto del profilo psicologico in 3-4 frasi.

IMPORTANTE:
- Questa è un'analisi speculativa basata su dati limitati
- Evita giudizi morali
- Sii obiettivo e rispettoso
- Indica il livello di confidenza delle tue inferenze

Formatta la risposta in modo chiaro e leggibile."""

        return prompt

    def _parse_response(self, response_text: str) -> dict:
        """Parsa la risposta di Gemini in un dizionario strutturato."""
        return {
            'analysis': response_text,
            'sections': self._extract_sections(response_text)
        }

    def _extract_sections(self, text: str) -> dict:
        """Estrae le sezioni dall'analisi."""
        sections = {
            'personalita': '',
            'valori_interessi': '',
            'comunicazione': '',
            'bisogni': '',
            'relazioni': '',
            'forze_vulnerabilita': '',
            'traumi': '',
            'attaccamento': '',
            'tipo_psicologico': '',
            'sintesi': ''
        }

        section_markers = [
            ('TRATTI DI PERSONALITÀ', 'personalita'),
            ('VALORI E INTERESSI', 'valori_interessi'),
            ('STILE DI COMUNICAZIONE', 'comunicazione'),
            ('BISOGNI PSICOLOGICI', 'bisogni'),
            ('DINAMICHE RELAZIONALI', 'relazioni'),
            ('PUNTI DI FORZA E VULNERABILITÀ', 'forze_vulnerabilita'),
            ('POSSIBILI TRAUMI', 'traumi'),
            ('STILE DI ATTACCAMENTO', 'attaccamento'),
            ('TIPO PSICOLOGICO', 'tipo_psicologico'),
            ('SINTESI', 'sintesi')
        ]

        for i, (marker, key) in enumerate(section_markers):
            start_idx = text.find(marker)
            if start_idx != -1:
                # Trova il prossimo marker
                end_idx = len(text)
                for next_marker, _ in section_markers[i+1:]:
                    next_idx = text.find(next_marker)
                    if next_idx != -1:
                        end_idx = next_idx
                        break

                sections[key] = text[start_idx:end_idx].strip()

        return sections


def analyze_from_screenshot(api_key: str, image: Image.Image) -> dict:
    """
    Analizza un profilo Instagram partendo da uno screenshot.
    """
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-3-pro-preview')

    prompt = """Analizza questo screenshot di un profilo Instagram.

Prima, estrai le seguenti informazioni visibili:
- Username
- Bio
- Numero di post, follower, following
- Qualsiasi altro dettaglio visibile

Poi, basandoti su queste informazioni, crea un profilo psicologico dettagliato seguendo questa struttura:

1. **TRATTI DI PERSONALITÀ** (Big Five: Apertura, Coscienziosità, Estroversione, Amabilità, Stabilità emotiva)
2. **VALORI E INTERESSI**
3. **STILE DI COMUNICAZIONE**
4. **BISOGNI PSICOLOGICI**
5. **DINAMICHE RELAZIONALI**
6. **PUNTI DI FORZA E VULNERABILITÀ**
7. **POSSIBILI TRAUMI**
   - Esperienze traumatiche che potrebbero aver influenzato questa persona
   - Segnali di ferite emotive non elaborate
   - Meccanismi di difesa emergenti
8. **STILE DI ATTACCAMENTO**
   - Tipo prevalente (Sicuro, Ansioso-Preoccupato, Evitante-Dismissivo, Disorganizzato)
   - Come si manifesta nelle relazioni
   - Pattern relazionali emergenti
9. **TIPO PSICOLOGICO**
   - Tipologia MBTI probabile (es. INTJ, ENFP, ecc.)
   - Enneagramma: tipo principale e possibile ala
   - Funzioni cognitive dominanti
10. **SINTESI**

Sii dettagliato ma obiettivo. Questa è un'analisi speculativa basata su dati limitati."""

    response = model.generate_content([prompt, image])

    return {
        'analysis': response.text,
        'source': 'screenshot'
    }
