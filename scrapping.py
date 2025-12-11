from bs4 import BeautifulSoup
import re
import random
import requests
user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:114.0) Gecko/20100101 Firefox/114.0", 
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.5735.110 Safari/537.36", 
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_4) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.4 Safari/605.1.15"
    ]
headers = {
            "User-Agent": random.choice(user_agents),
            "cookie": "medicalpolicy_disclaimer_accept_HCSC=YES;",
        }

url="https://news.ycombinator.com/news"
html_source = requests.get(url, headers=headers).text
with open("hacker_news.html", "w", encoding="utf-8") as f:
    f.write(html_source)
    
    
soup = BeautifulSoup(html_source, 'html.parser')


title_spans = soup.find_all('span', class_='titleline')

top_links = []
for span in title_spans:
    a_tag = span.find('a')
    if a_tag:
        text = a_tag.get_text()
        link = a_tag['href']
        top_links.append((text, link))



comments_links = soup.find_all('a', href=re.compile(r'item\?id=\d+'))
comments_links = [{'text': link.get_text(strip=True), 'url': link['href']} for link in comments_links if "ago" not in link.get_text(strip=True)]


#here we merge top links and comments , 
# but after  making sure to filter out the unnesserary links with " ago "

merged_links = []

for (title_text, title_url), comments in zip(top_links, comments_links):
    merged_links.append({
        "id": int(comments["url"].split("=")[-1]),
        "title": title_text,
        "story_url": title_url,
        "comments_url": f"https://news.ycombinator.com/{comments['url']}",
    })


def extract_comments_text(comments_html: str) -> str:
    soup_comments = BeautifulSoup(comments_html, "html.parser")

    comment_spans = soup_comments.select(".commtext")
    return "\n\n".join(span.get_text(separator=" ", strip=True) for span in comment_spans)

records = []

for link in merged_links:
    comments_url = link["comments_url"]
    resp = requests.get(comments_url, headers=headers, timeout=15)
    content = extract_comments_text(resp.text)
    records.append({
        "id": link["id"],
        "title": link["title"],
        "story_url": link["story_url"],
        "comments_url": comments_url,
        "content": content,
    })
    print(f"Fetched {comments_url} with {len(content)} chars")

# saving all as json as this is not " actual database like mongo"
import json
with open("comments.json", "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=2)