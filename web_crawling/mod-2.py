import requests
from bs4 import BeautifulSoup
import re
from collections import defaultdict
import json

class BrandNarrativeAnalyzer:
    def __init__(self, url):
        self.url = url
        self.soup = None
        self.analysis = {
            'taglines': [],
            'mission_vision': {},
            'about_us': {},
            'positioning': {},
            'brand_promise': {},
            'tone_voice': {},
            'key_messages': [],
            'initiatives': {}
        }
    
    def fetch_page(self):
        """Fetch and parse the webpage"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(self.url, headers=headers, timeout=10)
            response.raise_for_status()
            self.soup = BeautifulSoup(response.text, 'html.parser')
            return True
        except Exception as e:
            print(f"Error fetching page: {e}")
            return False
    
    def extract_taglines(self):
        """Extract prominent taglines and slogans"""
        taglines = []
        
        # Look for text in headers, hero sections, and prominent text
        for tag in ['h1', 'h2', 'h3']:
            headers = self.soup.find_all(tag)
            for header in headers:
                text = header.get_text(strip=True)
                if text and len(text) < 100 and text.isupper() and len(text.split()) <= 8:
                    taglines.append({
                        'text': text,
                        'tag': tag,
                        'context': 'Header'
                    })
        
        # Look for hashtags (campaign taglines)
        hashtags = re.findall(r'#\w+', str(self.soup))
        for tag in set(hashtags):
            taglines.append({
                'text': tag,
                'tag': 'hashtag',
                'context': 'Social/Campaign'
            })
        
        self.analysis['taglines'] = taglines
        return taglines
    
    def extract_mission_vision(self):
        """Extract mission and vision statements"""
        mission_keywords = ['mission', 'purpose', 'why we exist', 'what we do']
        vision_keywords = ['vision', 'future', 'goal', 'committed to', 'our impact']
        
        mission = []
        vision = []
        values = []
        
        paragraphs = self.soup.find_all(['p', 'div'])
        
        for para in paragraphs:
            text = para.get_text(strip=True)
            text_lower = text.lower()
            
            # Check for mission-related content
            if any(keyword in text_lower for keyword in mission_keywords):
                mission.append(text)
            
            # Check for vision-related content
            if any(keyword in text_lower for keyword in vision_keywords):
                vision.append(text)
            
            # Look for value statements (lists, commitments)
            if 'we believe' in text_lower or 'we value' in text_lower or 'committed to' in text_lower:
                values.append(text)
        
        self.analysis['mission_vision'] = {
            'mission_statements': mission[:3],  # Top 3 most relevant
            'vision_statements': vision[:3],
            'values': values[:5]
        }
        
        return self.analysis['mission_vision']
    
    def extract_about_narrative(self):
        """Extract 'About Us' style narratives"""
        # Look for about sections
        about_sections = self.soup.find_all(['section', 'div'], 
                                           class_=re.compile(r'about|story|narrative', re.I))
        
        narratives = []
        for section in about_sections:
            text = section.get_text(strip=True)
            if len(text) > 100:  # Substantial content
                narratives.append(text)
        
        # If no specific about section, look for introductory paragraphs
        if not narratives:
            first_paragraphs = self.soup.find_all('p', limit=5)
            for para in first_paragraphs:
                text = para.get_text(strip=True)
                if len(text) > 80:
                    narratives.append(text)
        
        self.analysis['about_us'] = {
            'narratives': narratives[:3],
            'character_count': sum(len(n) for n in narratives[:3])
        }
        
        return self.analysis['about_us']
    
    def analyze_positioning(self):
        """Analyze brand positioning"""
        text_content = self.soup.get_text().lower()
        
        # Category positioning indicators
        premium_indicators = ['premium', 'luxury', 'exclusive', 'curated', 'artisan']
        mass_indicators = ['affordable', 'accessible', 'everyday', 'value']
        
        # Functional vs Emotional indicators
        functional_words = ['proven', 'results', 'effective', 'technology', 'science', 
                          'clinical', 'tested', 'formula', 'performance']
        emotional_words = ['feel', 'inspire', 'empower', 'freedom', 'confidence', 
                         'beautiful', 'transform', 'love', 'care']
        
        premium_score = sum(1 for word in premium_indicators if word in text_content)
        mass_score = sum(1 for word in mass_indicators if word in text_content)
        functional_score = sum(1 for word in functional_words if word in text_content)
        emotional_score = sum(1 for word in emotional_words if word in text_content)
        
        # Determine positioning
        category_pos = "Premium" if premium_score > mass_score else \
                      "Mass-Market" if mass_score > premium_score else \
                      "Mid-Market/Hybrid"
        
        appeal_type = "Functional" if functional_score > emotional_score else \
                     "Emotional" if emotional_score > functional_score else \
                     "Balanced (Functional + Emotional)"
        
        # Extract price points if available
        prices = re.findall(r'\$\d+\.?\d*', str(self.soup))
        
        self.analysis['positioning'] = {
            'category': category_pos,
            'appeal_type': appeal_type,
            'functional_score': functional_score,
            'emotional_score': emotional_score,
            'price_points': list(set(prices))[:10],
            'premium_indicators_found': premium_score,
            'mass_indicators_found': mass_score
        }
        
        return self.analysis['positioning']
    
    def extract_brand_promise(self):
        """Extract core brand promise"""
        # Look for promise-like statements
        promise_patterns = [
            r'we (promise|guarantee|ensure|deliver)',
            r'you can (expect|trust|count on)',
            r'we\'re committed to',
            r'our (commitment|pledge|promise)'
        ]
        
        promises = []
        paragraphs = self.soup.find_all('p')
        
        for para in paragraphs:
            text = para.get_text(strip=True)
            for pattern in promise_patterns:
                if re.search(pattern, text, re.I):
                    promises.append(text)
                    break
        
        self.analysis['brand_promise'] = {
            'promise_statements': promises[:3],
            'proof_points': self.extract_proof_points()
        }
        
        return self.analysis['brand_promise']
    
    def extract_proof_points(self):
        """Extract proof and validation points"""
        proof_indicators = ['proof', 'proven', 'certified', 'tested', 'award', 
                          'recognized', 'verified', 'guarantee', 'results']
        
        proofs = []
        text_content = self.soup.get_text()
        
        sentences = re.split(r'[.!?]', text_content)
        for sentence in sentences:
            if any(indicator in sentence.lower() for indicator in proof_indicators):
                clean_sentence = sentence.strip()
                if 20 < len(clean_sentence) < 200:
                    proofs.append(clean_sentence)
        
        return proofs[:5]
    
    def analyze_tone_voice(self):
        """Analyze brand tone and voice"""
        text_content = self.soup.get_text().lower()
        
        # Tone indicators
        tone_analysis = {
            'professional': ['professional', 'expert', 'industry', 'quality'],
            'friendly': ['you', 'your', 'we', 'together', 'community'],
            'bold': ['bold', 'breakthrough', 'revolutionary', 'transform'],
            'authentic': ['authentic', 'real', 'honest', 'transparent', 'genuine'],
            'caring': ['care', 'wellbeing', 'health', 'support', 'help']
        }
        
        tone_scores = {}
        for tone, keywords in tone_analysis.items():
            score = sum(text_content.count(word) for word in keywords)
            tone_scores[tone] = score
        
        # Get dominant tones
        sorted_tones = sorted(tone_scores.items(), key=lambda x: x[1], reverse=True)
        
        self.analysis['tone_voice'] = {
            'dominant_tones': [tone for tone, score in sorted_tones[:3] if score > 0],
            'tone_scores': tone_scores,
            'uses_exclamations': text_content.count('!'),
            'uses_questions': text_content.count('?'),
            'first_person': text_content.count(' we ') + text_content.count(' our ')
        }
        
        return self.analysis['tone_voice']
    
    def extract_initiatives(self):
        """Extract social, sustainability, and other initiatives"""
        initiative_keywords = {
            'social': ['social impact', 'community', 'mental health', 'diversity', 'inclusion'],
            'sustainability': ['sustainability', 'environment', 'eco', 'green', 'planet'],
            'transparency': ['transparency', 'honest', 'open', 'nothing to hide'],
            'innovation': ['innovation', 'technology', 'research', 'development']
        }
        
        initiatives = defaultdict(list)
        
        paragraphs = self.soup.find_all(['p', 'div', 'section'])
        for para in paragraphs:
            text = para.get_text(strip=True)
            text_lower = text.lower()
            
            for category, keywords in initiative_keywords.items():
                if any(keyword in text_lower for keyword in keywords):
                    if len(text) > 50 and len(text) < 500:
                        initiatives[category].append(text)
        
        # Get unique and limit
        for category in initiatives:
            initiatives[category] = list(set(initiatives[category]))[:2]
        
        self.analysis['initiatives'] = dict(initiatives)
        return self.analysis['initiatives']
    
    def analyze(self):
        """Run complete analysis"""
        print(f"Analyzing: {self.url}")
        print("=" * 60)
        
        if not self.fetch_page():
            return None
        
        print("\n1. Extracting taglines...")
        self.extract_taglines()
        
        print("2. Extracting mission & vision...")
        self.extract_mission_vision()
        
        print("3. Extracting about narratives...")
        self.extract_about_narrative()
        
        print("4. Analyzing positioning...")
        self.analyze_positioning()
        
        print("5. Extracting brand promise...")
        self.extract_brand_promise()
        
        print("6. Analyzing tone & voice...")
        self.analyze_tone_voice()
        
        print("7. Extracting initiatives...")
        self.extract_initiatives()
        
        print("\n✓ Analysis complete!")
        return self.analysis
    
    def display_results(self):
        """Display formatted results"""
        print("\n" + "=" * 60)
        print("BRAND NARRATIVE & POSITIONING ANALYSIS")
        print("=" * 60)
        
        # Taglines
        print("\n📌 TAGLINES & SLOGANS")
        print("-" * 60)
        for tagline in self.analysis['taglines'][:5]:
            print(f"  • {tagline['text']}")
            print(f"    Context: {tagline['context']}\n")
        
        # Mission & Vision
        print("\n🎯 MISSION & VISION")
        print("-" * 60)
        mv = self.analysis['mission_vision']
        if mv.get('mission_statements'):
            print("Mission:")
            for stmt in mv['mission_statements'][:2]:
                print(f"  {stmt}\n")
        if mv.get('vision_statements'):
            print("Vision:")
            for stmt in mv['vision_statements'][:2]:
                print(f"  {stmt}\n")
        
        # Positioning
        print("\n📊 POSITIONING")
        print("-" * 60)
        pos = self.analysis['positioning']
        print(f"  Category: {pos['category']}")
        print(f"  Appeal Type: {pos['appeal_type']}")
        print(f"  Price Points: {', '.join(pos['price_points'][:5])}")
        print(f"  Functional Score: {pos['functional_score']}")
        print(f"  Emotional Score: {pos['emotional_score']}")
        
        # Brand Promise
        print("\n💎 BRAND PROMISE")
        print("-" * 60)
        for promise in self.analysis['brand_promise']['promise_statements'][:2]:
            print(f"  {promise}\n")
        
        # Tone & Voice
        print("\n🎤 TONE & VOICE")
        print("-" * 60)
        tv = self.analysis['tone_voice']
        print(f"  Dominant Tones: {', '.join(tv['dominant_tones'])}")
        print(f"  First-person usage: {tv['first_person']} occurrences")
        
        # Initiatives
        print("\n🌟 KEY INITIATIVES")
        print("-" * 60)
        for category, statements in self.analysis['initiatives'].items():
            if statements:
                print(f"\n  {category.upper()}:")
                for stmt in statements[:1]:
                    print(f"    • {stmt[:200]}...")
        
        print("\n" + "=" * 60)
    
    def export_json(self, filename='brand_analysis.json'):
        """Export analysis to JSON"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.analysis, f, indent=2, ensure_ascii=False)
        print(f"\n✓ Analysis exported to {filename}")


# Example usage
if __name__ == "__main__":
    # Analyze Biore brand page
    url = "https://mykaoshop.com/pages/biore"
    
    analyzer = BrandNarrativeAnalyzer(url)
    results = analyzer.analyze()
    
    if results:
        analyzer.display_results()
        analyzer.export_json()
        
        # Optional: Analyze competitor
        print("\n" + "=" * 60)
        print("To analyze competitors, create additional instances:")
        print("competitor = BrandNarrativeAnalyzer('competitor_url')")
        print("competitor.analyze()")
        print("competitor.display_results()")