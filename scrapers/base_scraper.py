from abc import ABC, abstractmethod
from typing import List, Dict
from bs4 import BeautifulSoup
import logging
import re

logger = logging.getLogger(__name__)

class BaseScraper(ABC):
    @abstractmethod
    async def scrape(self, keyword: str, lang: str) -> List[Dict]:
        pass
    
    def keyword_matches(self, keyword: str, text: str) -> bool:
        """
        Check if keyword matches text using word boundaries.
        This prevents 'java' from matching 'javascript' or 'javafx'.
        
        For multi-word keywords (e.g. 'software engineer'), it checks
        if all words appear in the text (flexible matching).
        """
        if not keyword or not text:
            return False

        keyword_lower = keyword.lower().strip()
        text_lower = text.lower().strip()

        # For multi-word keywords, check if all words appear
        words = keyword_lower.split()
        if len(words) > 1:
            return all(word in text_lower for word in words)

        # For single-word keywords, use word boundary matching
        # \b matches word boundaries (transitions between word and non-word chars)
        pattern = r'\b' + re.escape(keyword_lower) + r'\b'
        return bool(re.search(pattern, text_lower))

    def clean_description(self, text: str) -> str:
        """
        Sanitize description to remove images and potentially unsafe/unwanted tags 
        while preserving text and structure.
        """
        if not text:
            return ""
            
        try:
            # Check if text looks like HTML
            if not ("<" in text and ">" in text):
                return text

            soup = BeautifulSoup(text, "html.parser")
            
            # Remove images and media
            for tag in soup.find_all(["img", "svg", "figure", "picture", "video", "audio", "iframe", "object", "embed", "script", "style"]):
                tag.decompose()
                
            # Remove elements with v: prefixes (VML) often found in RSS
            # BeautifulSoup with html.parser might handle namespaces poorly, but we can try to catch common ones
            # or just iterate all and check name
            
            return str(soup)

        except Exception as e:
            logger.warning(f"Error cleaning description: {e}")
            return text
