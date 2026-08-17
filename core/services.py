import urllib.request
import json
import logging

logger = logging.getLogger(__name__)

def fetch_json_from_api(url, headers=None, timeout=6):
    """Utility to fetch live JSON response from external REST APIs."""
    if headers is None:
        headers = {
            'User-Agent': 'EduHub-Platform/1.0 (Python/Django Educational Platform)'
        }
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            if response.status == 200:
                data = json.loads(response.read().decode('utf-8'))
                return data
    except Exception as e:
        logger.warning(f"Error fetching API {url}: {e}")
        return None
    return None

def get_live_dev_articles(tag='python', limit=8):
    """
    Fetches REAL-TIME live articles from Dev.to REST API.
    API Endpoint: https://dev.to/api/articles?tag={tag}&per_page={limit}
    No API Key required.
    """
    url = f"https://dev.to/api/articles?tag={tag}&per_page={limit}"
    articles = fetch_json_from_api(url)
    
    if not articles or not isinstance(articles, list):
        return []

    formatted_articles = []
    for item in articles:
        formatted_articles.append({
            'id': item.get('id'),
            'title': item.get('title'),
            'description': item.get('description'),
            'url': item.get('url'),
            'cover_image': item.get('cover_image') or item.get('social_image') or 'https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5?auto=format&fit=crop&w=600&q=80',
            'published_at': item.get('readable_publish_date'),
            'reading_time': item.get('reading_time_minutes', 5),
            'reactions_count': item.get('public_reactions_count', 0),
            'comments_count': item.get('comments_count', 0),
            'author_name': item.get('user', {}).get('name', 'Tech Author'),
            'author_avatar': item.get('user', {}).get('profile_image_90', 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=150&q=80'),
            'tags': item.get('tag_list', []),
        })
    return formatted_articles

def get_live_github_repos(topic='django', limit=6):
    """
    Fetches REAL-TIME live repositories from GitHub Search REST API.
    API Endpoint: https://api.github.com/search/repositories?q={topic}+topic:learning&sort=stars
    No API Key required.
    """
    url = f"https://api.github.com/search/repositories?q={topic}&sort=stars&order=desc&per_page={limit}"
    data = fetch_json_from_api(url)

    if not data or 'items' not in data:
        return []

    repos = []
    for repo in data.get('items', []):
        repos.append({
            'id': repo.get('id'),
            'name': repo.get('name'),
            'full_name': repo.get('full_name'),
            'description': repo.get('description') or 'Open source educational repository.',
            'html_url': repo.get('html_url'),
            'stars': repo.get('stargazers_count', 0),
            'forks': repo.get('forks_count', 0),
            'language': repo.get('language') or 'Python',
            'owner': repo.get('owner', {}).get('login', 'developer'),
            'owner_avatar': repo.get('owner', {}).get('avatar_url', 'https://github.githubassets.com/images/modules/logos_page/GitHub-Mark.png'),
            'updated_at': repo.get('updated_at', '')[:10],
        })
    return repos
