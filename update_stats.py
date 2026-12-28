import os
import re
import requests

USERNAME = "SarthC"
TOKEN = os.environ["ACCESS_TOKEN"]
HEADERS = {"Authorization": f"Bearer {TOKEN}"}

QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER) {
      totalCount
      nodes {
        stargazerCount
      }
    }
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
    }
    repositoriesContributedTo(contributionTypes: [COMMIT, PULL_REQUEST, ISSUE]) {
      totalCount
    }
  }
}
"""

def fetch_stats():
    resp = requests.post(
        "https://api.github.com/graphql",
        json={"query": QUERY, "variables": {"login": USERNAME}},
        headers=HEADERS,
    )
    resp.raise_for_status()
    data = resp.json()["data"]["user"]

    repos = data["repositories"]["totalCount"]
    contributed = data["repositoriesContributedTo"]["totalCount"]
    stars = sum(node["stargazerCount"] for node in data["repositories"]["nodes"])
    commits = (
        data["contributionsCollection"]["totalCommitContributions"]
        + data["contributionsCollection"]["restrictedContributionsCount"]
    )
    followers = data["followers"]["totalCount"]
    return repos, contributed, stars, commits, followers

def update_svg(repos, contributed, stars, commits, followers):
    with open("dark_mode.svg", "r", encoding="utf-8") as f:
        svg = f.read()

    # Updates the placeholder IDs inside dark_mode.svg
    svg = re.sub(r'id="repo_data">[^<]*', f'id="repo_data">{repos:,}', svg)
    svg = re.sub(r'id="contrib_data">[^<]*', f'id="contrib_data">{contributed:,}', svg)
    svg = re.sub(r'id="star_data">[^<]*', f'id="star_data">{stars:,}', svg)
    svg = re.sub(r'id="commit_data">[^<]*', f'id="commit_data">{commits:,}', svg)
    svg = re.sub(r'id="follower_data">[^<]*', f'id="follower_data">{followers:,}', svg)

    with open("dark_mode.svg", "w", encoding="utf-8") as f:
        f.write(svg)

if __name__ == "__main__":
    stats = fetch_stats()
    update_svg(*stats)
    print(f"Updated stats: repos={stats[0]}, contributed={stats[1]}, stars={stats[2]}, commits={stats[3]}, followers={stats[4]}")
