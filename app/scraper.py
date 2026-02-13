
import requests
from bs4 import BeautifulSoup
import csv
import time
from typing import List, Dict
import os

class BooksScraper:
    """Scraper for books.toscrape.com website"""
    
    BASE_URL = "https://books.toscrape.com/"
    HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    def __init__(self, csv_file: str = 'books_data.csv'):
        self.csv_file = csv_file
        self.books = []
    
    def get_page_url(self, page: int) -> str:
        """Generate URL for the specified page number"""
        if page == 1:
            return self.BASE_URL
        else:
            return f"{self.BASE_URL}catalogue/page-{page}.html"
    
    def scrape_page(self, page: int = 1) -> List[Dict]:
        """
        Scrape books from a specific page
        
        Args:
            page (int): Page number to scrape (default: 1)
            
        Returns:
            List[Dict]: List of book data dictionaries
        """
        try:
            url = self.get_page_url(page)
            print(f"Scraping page {page} from {url}...")
            
            # Send GET request
            response = requests.get(url, headers=self.HEADERS, timeout=10)
            response.raise_for_status()
            
            # Parse HTML content
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract book data
            self.books = []
            for book in soup.find_all('article', class_='product_pod'):
                try:
                    title = book.h3.a['title']
                    price = book.find('p', class_='price_color').text
                    availability = book.find('p', class_='instock availability').text.strip()
                    rating = book.find('p', class_='star-rating')['class'][1]
                    
                    self.books.append({
                        'Title': title,
                        'Price': price,
                        'Availability': availability,
                        'Rating': rating
                    })
                except Exception as e:
                    print(f"Error extracting book data: {e}")
                    continue
            
            print(f"Found {len(self.books)} books on page {page}")
            return self.books
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching page {page}: {e}")
            return []
    
    def save_to_csv(self):
        """Save scraped books data to CSV file, appending to existing data"""
        try:
            if not self.books:
                print("No books found to save.")
                return False
            
            all_books = list(self.books)  # Start with new books
            existing_titles = set()
            
            # Check if CSV file exists and load existing data
            if os.path.exists(self.csv_file):
                try:
                    with open(self.csv_file, 'r', encoding='utf-8') as f:
                        reader = csv.DictReader(f)
                        existing_books = list(reader)
                        
                        # Track existing titles to avoid duplicates
                        for book in existing_books:
                            existing_titles.add(book['Title'])
                            # Add existing books that don't overlap with new scrape
                            if book['Title'] not in {b['Title'] for b in self.books}:
                                all_books.append(book)
                        
                        # Add existing books to the beginning to maintain order
                        all_books = existing_books + [b for b in self.books if b['Title'] not in existing_titles]
                        
                except Exception as e:
                    print(f"Warning: Could not read existing CSV: {e}")
                    all_books = list(self.books)
            
            # Write all books to CSV
            with open(self.csv_file, 'w', newline='', encoding='utf-8') as f:
                fieldnames = all_books[0].keys()
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(all_books)
            
            num_new_books = len([b for b in self.books if b['Title'] not in existing_titles])
            print(f"✓ Successfully saved {num_new_books} new books to {self.csv_file}")
            print(f"  Total books in CSV: {len(all_books)}")
            return True
            
        except Exception as e:
            print(f"Error saving to CSV: {e}")
            return False
    
    def scrape_and_save(self, page: int = 1) -> bool:
        """Scrape a page and save results to CSV"""
        self.scrape_page(page)
        return self.save_to_csv()


# Usage
if __name__ == "__main__":
    # Change the page number here to scrape different pages
    PAGE_NUMBER = 2  # Set to 2 for page 2, 3 for page 3, etc.
    
    scraper = BooksScraper(csv_file='books_data.csv')
    scraper.scrape_and_save(page=PAGE_NUMBER)