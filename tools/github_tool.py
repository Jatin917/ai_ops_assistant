import httpx

GITHUB_SEARCH_URL = "https://api.github.com/search/repositories"


async def search_repositories(
    query: str,
    sort: str = "stars",
    per_page: int = 10,
) -> list[dict]:
    """
    Search GitHub repositories. Returns list of repos with name, stars, description, language.
    """
    params = {"q": query, "sort": sort, "per_page": per_page}
    headers = {"Accept": "application/vnd.github.v3+json"}
    async with httpx.AsyncClient() as client:
        res = await client.get(GITHUB_SEARCH_URL, params=params, headers=headers)
        res.raise_for_status()
        data = res.json()
    items = []
    for repo in data.get("items", []):
        items.append({
            "name": repo.get("full_name"),
            "url": repo.get("html_url"),
            "stars": repo.get("stargazers_count", 0),
            "description": repo.get("description") or "",
            "language": repo.get("language") or "",
        })
    return items
