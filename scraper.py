import instaloader
import re
from typing import Optional


class InstagramScraper:
    def __init__(self, username: str = None, password: str = None):
        """
        Inizializza lo scraper Instagram.

        Args:
            username: Username Instagram per login (opzionale, ma necessario per alcuni profili)
            password: Password Instagram
        """
        self.loader = instaloader.Instaloader(
            download_pictures=False,
            download_videos=False,
            download_video_thumbnails=False,
            download_geotags=False,
            download_comments=False,
            save_metadata=False,
            compress_json=False
        )

        if username and password:
            try:
                self.loader.login(username, password)
                self.logged_in = True
            except Exception as e:
                print(f"Login fallito: {e}")
                self.logged_in = False
        else:
            self.logged_in = False

    def extract_username_from_url(self, url: str) -> Optional[str]:
        """Estrae l'username da un URL Instagram."""
        patterns = [
            r'instagram\.com/([^/?]+)',
            r'instagr\.am/([^/?]+)',
        ]

        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                username = match.group(1)
                # Rimuovi parametri o slash finali
                username = username.split('?')[0].strip('/')
                # Ignora pagine speciali
                if username not in ['p', 'reel', 'stories', 'explore', 'accounts']:
                    return username
        return None

    def get_profile_data(self, username_or_url: str) -> dict:
        """
        Recupera i dati di un profilo Instagram.

        Args:
            username_or_url: Username o URL del profilo

        Returns:
            Dizionario con i dati del profilo
        """
        # Estrai username se è un URL
        if 'instagram.com' in username_or_url or 'instagr.am' in username_or_url:
            username = self.extract_username_from_url(username_or_url)
        else:
            username = username_or_url.lstrip('@')

        if not username:
            raise ValueError("Impossibile estrarre l'username dall'URL fornito")

        try:
            profile = instaloader.Profile.from_username(self.loader.context, username)

            # Raccogli informazioni base
            profile_data = {
                'username': profile.username,
                'full_name': profile.full_name,
                'bio': profile.biography,
                'followers': profile.followers,
                'following': profile.followees,
                'posts_count': profile.mediacount,
                'is_private': profile.is_private,
                'is_verified': profile.is_verified,
                'external_url': profile.external_url,
                'business_category': profile.business_category_name if hasattr(profile, 'business_category_name') else None,
                'profile_pic_url': profile.profile_pic_url,
            }

            # Raccogli caption degli ultimi post (se il profilo non è privato)
            posts_descriptions = []
            if not profile.is_private:
                try:
                    post_count = 0
                    for post in profile.get_posts():
                        if post_count >= 12:  # Ultimi 12 post
                            break
                        if post.caption:
                            posts_descriptions.append({
                                'caption': post.caption[:500],  # Limita lunghezza
                                'likes': post.likes,
                                'comments': post.comments,
                                'date': post.date_local.strftime('%Y-%m-%d') if post.date_local else None,
                                'is_video': post.is_video
                            })
                        post_count += 1
                except Exception as e:
                    print(f"Errore nel recupero dei post: {e}")

            profile_data['recent_posts'] = posts_descriptions

            # Crea una descrizione testuale dei post per l'analisi
            if posts_descriptions:
                posts_text = "\n".join([
                    f"- Post {i+1}: {p['caption'][:200]}... (Likes: {p['likes']}, Comments: {p['comments']})"
                    for i, p in enumerate(posts_descriptions[:6])
                ])
                profile_data['posts_descriptions'] = posts_text
            else:
                profile_data['posts_descriptions'] = "Profilo privato o nessun post disponibile"

            return profile_data

        except instaloader.exceptions.ProfileNotExistsException:
            raise ValueError(f"Il profilo '{username}' non esiste")
        except instaloader.exceptions.ConnectionException as e:
            raise ConnectionError(f"Errore di connessione: {e}")
        except instaloader.exceptions.LoginRequiredException:
            raise PermissionError("Questo profilo richiede il login per essere visualizzato")
        except Exception as e:
            raise Exception(f"Errore nel recupero del profilo: {e}")


def format_profile_for_display(profile_data: dict) -> str:
    """Formatta i dati del profilo per la visualizzazione."""
    lines = [
        f"**Username:** @{profile_data['username']}",
        f"**Nome:** {profile_data['full_name'] or 'N/A'}",
        f"**Bio:** {profile_data['bio'] or 'Nessuna bio'}",
        f"**Follower:** {profile_data['followers']:,}",
        f"**Following:** {profile_data['following']:,}",
        f"**Post:** {profile_data['posts_count']:,}",
    ]

    if profile_data['is_verified']:
        lines.append("**Verificato**")

    if profile_data['is_private']:
        lines.append("**Profilo Privato**")

    if profile_data.get('external_url'):
        lines.append(f"**Sito:** {profile_data['external_url']}")

    if profile_data.get('business_category'):
        lines.append(f"**Categoria:** {profile_data['business_category']}")

    return "\n\n".join(lines)
