import bz2
import re
import json 
import os


KEYWORDS = [
    "disaster", "earthquake", "flood", "cyclone", "tsunami",
    "hurricane", "tornado", "landslide", "drought", "famine",
    "radiation", "nuclear", "chemical", "biological", "epidemic",
    "pandemic", "first aid", "survival", "emergency", "rescue",
    "evacuation", "relief", "hazard", "fire", "explosion",
    "poisoning", "injury", "trauma", "medicine", "hospital",
    "water purification", "shelter", "food safety", "storm"
]
BLACKLIST = [
    "restaurant", "film", "music", "album", "song", "actor",
    "footballer", "cricket", "sports", "politician", "election",
    "explosion", "attack", "bombing", "shooting", "murder"
]

def is_relevant(title, text):
    title_lower = title.lower()
    text_lower = text.lower()

    if any(word in title_lower for word in BLACKLIST):
        return False

    if any(keyword in title_lower for keyword in KEYWORDS):
        return True
    
    keyword_hits = sum(1 for keyword in KEYWORDS if keyword in text_lower)
    if keyword_hits >=5:
        return True
    
    return False

def clean_text(text):
    text = re.sub(r'\[\[.*?\]\]', '', text)
    text = re.sub(r'{{.*?}}', '', text)
    text = re.sub(r'<.*?>', '', text)
    text = re.sub(r'&lt;.*?&gt;', '', text) #removes encoded html tags
    text = re.sub(r'&\w+;', '', text) #removes other html entities like &quot;
    text = re.sub(r'\|\s*\w+\s*=\s*[^|]*', '', text) #removes wiki table markup 
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def parse_wiki_dump(bz2_path, output_path):
    print("Opening Wikipedia dump...")

    relevant_articles = []
    article_count = 0
    relevant_count = 0 

    title_pattern = re.compile(r'<title>(.*?)</title>', re.DOTALL)
    text_pattern = re.compile(r'<text[^>]*>(.*?)</text>', re.DOTALL)

    with bz2.open(bz2_path, 'rt', encoding = 'utf-8') as f:
        buffer = []
        in_article = False 

        for line in f:
            if '<page>' in line:
                buffer = []
                in_article = True 

            if in_article:
                buffer.append(line)

            if '</page>' in line and in_article:
                in_article = False 
                article_text = ''.join(buffer)

                title_match = title_pattern.search(article_text)
                text_match = text_pattern.search(article_text)

                if title_match and text_match:
                    title = title_match.group(1).strip()
                    text = clean_text(text_match.group(1))

                    if '#REDIRECT' in text or len(text) < 200:
                        continue

                    article_count += 1 

                    if is_relevant(title, text):
                        relevant_articles.append({
                            "title": title,
                            "text": text
                        })
                        relevant_count += 1

                        if relevant_count % 100 == 0:
                            print(f"Found {relevant_count} relevant articles...")
                        
    os.makedirs(os.path.dirname(output_path), exist_ok = True)
    with open(output_path, 'w', encoding = 'utf-8') as f:
        json.dump(relevant_articles, f, ensure_ascii=False, indent=2)

    print(f"\nDone!")
    print(f"Total articles scanned: {article_count}")
    print(f"Relevant articles saved: {relevant_count}")

if __name__ == "__main__":
    parse_wiki_dump(
        bz2_path="../simplewiki-latest-pages-articles.xml.bz2",
        output_path="../wiki/filtered_articles.json"
    )
