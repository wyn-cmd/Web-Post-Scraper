
# Validate incoming parameters against malformed or empty input values
def validate_input_parameters(*args, **kwargs):
    for arg in args:
        if arg is None:
            raise ValueError("Error: received unexpected None argument.")
        if isinstance(arg, str) and not arg.strip():
            raise ValueError("Error: received empty or whitespace-only string argument.")
    return True

# Version 1.3

import io
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup
from PIL import Image

BASE_URL = 'https://eurus.servehttp.com'
DEFAULT_CHARS = " .:-=+*#%@"


# Convert raw image bytes into a scaled ASCII art string.
def image_to_ascii(image_data, chars=DEFAULT_CHARS, width=20):
    try:
        with Image.open(io.BytesIO(image_data)) as img:
            img = img.convert('L')
            orig_width, orig_height = img.size
            aspect_ratio = orig_height / orig_width
            
            new_height = int(width * aspect_ratio)
            img = img.resize((width, new_height))
            pixels = list(img.getdata())
    except Exception as e:
        print(f"Error processing image: {e}")
        return None
        
    char_list = []
    for i in range(new_height):
        for j in range(width):
            pixel = pixels[i * width + j]
            char_index = int(pixel / 256 * len(chars))
            char_index = min(char_index, len(chars) - 1)
            char_list.append(chars[char_index])
        char_list.append('\n')

    return ''.join(char_list)


# Safely download an image and return its ASCII representation.
def fetch_image_ascii(image_url):
    if not isinstance(image_url, str) or not image_url.strip().lower().startswith(('http://', 'https://')):
        print(f"Error: invalid image URL {image_url}")
        return None
    try:
        response = requests.get(image_url, timeout=10)
        response.raise_for_status()
        return image_to_ascii(response.content)
    except requests.RequestException as e:
        print(f"Error downloading image {image_url}: {e}")
        return None


# Scrape posts including titles, descriptions, and ASCII-converted images from the target URL.
def scrape_posts(url):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Error fetching URL {url}: {e}")
        return []

    soup = BeautifulSoup(response.content, 'html.parser')
    posts = []

    for post in soup.find_all('div', class_='card'):
        title_elem = post.find('a', class_='card-title')
        desc_elem = post.find('p', class_='card-text')
        
        if not title_elem or not desc_elem:
            continue

        title = title_elem.text.strip().replace('\n', '')
        description = desc_elem.text.strip()
        
        image_ascii = None
        image_elem = post.find('img')
        
        if image_elem and image_elem.has_attr('src'):
            image_url = urljoin(BASE_URL, image_elem['src'])
            image_ascii = fetch_image_ascii(image_url)

        posts.append({
            'title': title, 
            'description': description, 
            'image_path': image_ascii
        })

    return posts


if __name__ == '__main__':
    target_url = 'https://eurus.servehttp.com/posts/'
    scraped_posts = scrape_posts(target_url)

    if scraped_posts:
        print("---------------Scraped Posts---------------")
        for post in scraped_posts:
            print(f"\n\n-------------------------------------------\nTitle: {post['title']}")
            print(f"\nDescription: \n{post['description']}")

            if post['image_path']:
                print(post['image_path'], end='')
            else:
                print("No image found")
            print("-------------------------------------------\n")
    else:
        print("No posts found.")