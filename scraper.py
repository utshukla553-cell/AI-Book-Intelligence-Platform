
import os
import django
import requests
from bs4 import BeautifulSoup
import time

# Django Setup
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from books.models import Book

def scrape_all_books():
    # Base URL website ka
    base_url = "https://books.toscrape.com/catalogue/"
    # Pehla page yahan se shuru hoga
    current_page_url = "https://books.toscrape.com/catalogue/page-1.html"
    
    page_count = 1
    print("🚀 Scraper Start ho raha hai...")

    while current_page_url:
        print(f"📄 Page {page_count} ka data nikal raha hoon...")
        
        try:
            response = requests.get(current_page_url)
            soup = BeautifulSoup(response.text, 'html.parser')
            books = soup.find_all('article', class_='product_pod')

            for book in books:
                title = book.h3.a['title']
                price = book.find('p', class_='price_color').text
                link = book.h3.a['href']
                
                # URL ko sahi format mein set karna
                if 'catalogue/' in link:
                    full_url = "https://books.toscrape.com/" + link
                else:
                    full_url = "https://books.toscrape.com/catalogue/" + link
                
                # Database mein save/update karna
                Book.objects.get_or_create(
                    title=title,
                    defaults={
                        'description': f"Price: {price}. Scraped from books.toscrape.com",
                        'book_url': full_url,
                    }
                )

            # --- AGLE PAGE KA LOGIC ---
            next_btn = soup.find('li', class_='next')
            if next_btn and page_count < 10: # Abhi ke liye 10 pages (200 books) limit rakhi hai
                next_page_url = next_btn.a['href']
                # Next page ka full URL banana
                current_page_url = base_url + next_page_url
                page_count += 1
                time.sleep(1) # Website block na kare isliye 1 second ka break
            else:
                current_page_url = None # Loop khatam

        except Exception as e:
            print(f"Error aayi bhai: {e}")
            break

    print(f"✅ Kaam ho gaya! Ab database mein total {Book.objects.count()} books hain.")

if __name__ == "__main__":
    scrape_all_books()