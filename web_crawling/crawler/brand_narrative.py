"""
Brand Narrative & Positioning Analysis Module
Comprehensive tool for analyzing brand narratives, positioning, and differentiation
"""

import json
import csv
from typing import List, Dict, Optional, Tuple, Set
from dataclasses import dataclass, asdict, field
from enum import Enum
from datetime import datetime
import pandas as pd
from pathlib import Path
from collections import defaultdict
import statistics


class PositioningCategory(Enum):
    """Category positioning options"""
    MASS = "mass"
    PREMIUM = "premium"
    LUXURY = "luxury"
    VALUE = "value"
    NICHE = "niche"


class AppealType(Enum):
    """Brand appeal type options"""
    FUNCTIONAL = "functional"
    EMOTIONAL = "emotional"
    HYBRID = "hybrid"


@dataclass
class Brand:
    """Brand narrative and positioning data structure"""
    name: str
    tagline: str = ""
    mission: str = ""
    vision: str = ""
    about_us: str = ""
    positioning: PositioningCategory = PositioningCategory.MASS
    appeal: AppealType = AppealType.FUNCTIONAL
    promise: str = ""
    differentiation: str = ""
    website: str = ""
    metadata: Dict = field(default_factory=dict)

    def to_dict(self, include_metadata: bool = False) -> Dict:
        """Convert brand to dictionary"""
        data = {
            'name': self.name,
            'tagline': self.tagline,
            'mission': self.mission,
            'vision': self.vision,
            'about_us': self.about_us,
            'positioning': self.positioning.value,
            'appeal': self.appeal.value,
            'promise': self.promise,
            'differentiation': self.differentiation,
            'website': self.website
        }
        if include_metadata and self.metadata:
            data['metadata'] = json.dumps(self.metadata)
        return data

    @classmethod
    def from_dict(cls, data: Dict) -> 'Brand':
        """Create brand from dictionary"""
        data_copy = data.copy()
        if isinstance(data_copy.get('positioning'), str):
            data_copy['positioning'] = PositioningCategory(data_copy['positioning'])
        if isinstance(data_copy.get('appeal'), str):
            data_copy['appeal'] = AppealType(data_copy['appeal'])
        return cls(**data_copy)

    def get_narrative_length(self) -> int:
        """Calculate total narrative word count"""
        text = f"{self.tagline} {self.mission} {self.vision} {self.about_us} {self.promise} {self.differentiation}"
        return len([w for w in text.split() if w])

    def get_narrative_summary(self) -> str:
        """Get a concise summary of brand narrative"""
        summary_parts = []
        if self.tagline:
            summary_parts.append(f"'{self.tagline}'")
        if self.promise:
            summary_parts.append(f"Promise: {self.promise[:50]}")
        if self.differentiation:
            summary_parts.append(f"Differentiation: {self.differentiation[:50]}")
        return " | ".join(summary_parts) if summary_parts else "No narrative data"


class BrandPositioningAnalyzer:
    """Core module for brand narrative and positioning analysis"""

    def __init__(self):
        """Initialize the analyzer"""
        self.brands: Dict[str, Brand] = {}
        self.analysis_history: List[Dict] = []
        self.stopwords = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'as', 'is', 'are', 'was', 'were', 'be',
            'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
            'would', 'could', 'should', 'may', 'might', 'must', 'can', 'it', 'its'
        }

    def add_brand(self,
                  name: str,
                  tagline: str = "",
                  mission: str = "",
                  vision: str = "",
                  about_us: str = "",
                  positioning: str = "mass",
                  appeal: str = "functional",
                  promise: str = "",
                  differentiation: str = "",
                  metadata: Optional[Dict] = None) -> Brand:
        """Add a new brand to the analyzer"""
        if name in self.brands:
            raise ValueError(f"Brand '{name}' already exists")

        brand = Brand(
            name=name,
            tagline=tagline,
            mission=mission,
            vision=vision,
            about_us=about_us,
            positioning=PositioningCategory(positioning),
            appeal=AppealType(appeal),
            promise=promise,
            differentiation=differentiation,
            metadata=metadata or {}
        )
        self.brands[name] = brand
        self._record_action(f"Added brand: {name}")
        return brand

    def update_brand(self, name: str, **kwargs) -> Brand:
        """Update an existing brand"""
        if name not in self.brands:
            raise ValueError(f"Brand '{name}' not found")

        brand = self.brands[name]
        for key, value in kwargs.items():
            if key == 'positioning':
                value = PositioningCategory(value) if isinstance(value, str) else value
            elif key == 'appeal':
                value = AppealType(value) if isinstance(value, str) else value
            if hasattr(brand, key):
                setattr(brand, key, value)

        self._record_action(f"Updated brand: {name}")
        return brand

    def remove_brand(self, name: str) -> None:
        """Remove a brand from the analyzer"""
        if name in self.brands:
            del self.brands[name]
            self._record_action(f"Removed brand: {name}")
        else:
            raise ValueError(f"Brand '{name}' not found")

    def get_brand(self, name: str) -> Brand:
        """Retrieve a specific brand"""
        if name not in self.brands:
            raise ValueError(f"Brand '{name}' not found")
        return self.brands[name]

    def get_all_brands(self) -> List[Brand]:
        """Get all brands"""
        return list(self.brands.values())

    def _record_action(self, action: str) -> None:
        """Record analysis actions in history"""
        self.analysis_history.append({
            'timestamp': datetime.now().isoformat(),
            'action': action
        })

    def _extract_keywords(self, text: str, min_length: int = 3) -> Set[str]:
        """Extract meaningful keywords from text"""
        words = text.lower().split()
        keywords = set()
        for word in words:
            # Remove punctuation
            word = ''.join(c for c in word if c.isalnum())
            if len(word) >= min_length and word not in self.stopwords:
                keywords.add(word)
        return keywords

    def comparison_by_positioning(self) -> Dict[str, List[Brand]]:
        """Group brands by positioning category"""
        grouped = {}
        for category in PositioningCategory:
            grouped[category.value] = [
                b for b in self.brands.values()
                if b.positioning == category
            ]
        return grouped

    def comparison_by_appeal(self) -> Dict[str, List[Brand]]:
        """Group brands by appeal type"""
        grouped = {}
        for appeal_type in AppealType:
            grouped[appeal_type.value] = [
                b for b in self.brands.values()
                if b.appeal == appeal_type
            ]
        return grouped

    def positioning_matrix(self) -> Dict[str, Dict[str, List[str]]]:
        """Create positioning matrix (positioning vs appeal)"""
        matrix = {}
        for pos in PositioningCategory:
            matrix[pos.value] = {}
            for appeal in AppealType:
                matrix[pos.value][appeal.value] = [
                    b.name for b in self.brands.values()
                    if b.positioning == pos and b.appeal == appeal
                ]
        return matrix

    def differentiation_analysis(self) -> Dict:
        """Analyze differentiation points across brands"""
        analysis = {
            'total_brands': len(self.brands),
            'differentiation_summary': {},
            'positioning_clusters': self.comparison_by_positioning(),
            'appeal_clusters': self.comparison_by_appeal()
        }

        # Identify positioning crowding
        for pos_cat, brands in analysis['positioning_clusters'].items():
            if len(brands) > 1:
                analysis['differentiation_summary'][pos_cat] = {
                    'count': len(brands),
                    'brands': [b.name for b in brands],
                    'status': 'crowded' if len(brands) > 2 else 'occupied',
                    'risk_level': 'high' if len(brands) > 3 else 'medium' if len(brands) > 2 else 'low'
                }

        return analysis

    def find_positioning_gaps(self) -> List[Tuple[str, str]]:
        """Identify unoccupied positioning spaces"""
        matrix = self.positioning_matrix()
        gaps = []
        for pos, appeals in matrix.items():
            for appeal, brands in appeals.items():
                if not brands:
                    gaps.append((pos, appeal))
        return gaps

    def find_white_space_opportunities(self) -> Dict:
        """Identify strategic white space opportunities"""
        gaps = self.find_positioning_gaps()
        positioning_clusters = self.comparison_by_positioning()

        opportunities = {
            'uncontested_segments': gaps,
            'underserved_positioning': {},
            'high_competition_zones': []
        }

        # Identify underserved (1 brand only) and overserved (3+ brands) zones
        for pos, brands in positioning_clusters.items():
            if len(brands) == 1:
                opportunities['underserved_positioning'][pos] = brands[0].name
            elif len(brands) >= 3:
                opportunities['high_competition_zones'].append({
                    'positioning': pos,
                    'brand_count': len(brands),
                    'brands': [b.name for b in brands]
                })

        return opportunities

    def semantic_similarity_check(self, brand1: str, brand2: str) -> Dict:
        """Compare narrative similarity between two brands"""
        if brand1 not in self.brands or brand2 not in self.brands:
            raise ValueError("One or both brands not found")

        b1, b2 = self.brands[brand1], self.brands[brand2]

        # Extract keywords from key narrative elements
        text1 = f"{b1.tagline} {b1.mission} {b1.promise} {b1.differentiation}"
        text2 = f"{b2.tagline} {b2.mission} {b2.promise} {b2.differentiation}"

        keywords1 = self._extract_keywords(text1)
        keywords2 = self._extract_keywords(text2)

        if not keywords1 or not keywords2:
            overlap = 0
            common_words = []
        else:
            common_words = list(keywords1 & keywords2)
            overlap = len(common_words) / len(keywords1 | keywords2)

        return {
            'brand1': brand1,
            'brand2': brand2,
            'similarity_score': round(overlap, 3),
            'common_keywords': common_words,
            'unique_to_brand1': list(keywords1 - keywords2),
            'unique_to_brand2': list(keywords2 - keywords1),
            'assessment': 'highly similar' if overlap > 0.3 else 'similar' if overlap > 0.15 else 'distinct',
            'differentiation_risk': 'high' if overlap > 0.3 else 'medium' if overlap > 0.15 else 'low'
        }

    def similarity_matrix(self) -> Dict[str, Dict[str, float]]:
        """Generate similarity matrix between all brands"""
        brands_list = list(self.brands.keys())
        matrix = {}

        for i, brand1 in enumerate(brands_list):
            matrix[brand1] = {}
            for j, brand2 in enumerate(brands_list):
                if i == j:
                    matrix[brand1][brand2] = 1.0
                elif j < i:
                    matrix[brand1][brand2] = matrix[brand2][brand1]
                else:
                    result = self.semantic_similarity_check(brand1, brand2)
                    matrix[brand1][brand2] = result['similarity_score']

        return matrix

    def competitive_narrative_analysis(self) -> Dict:
        """Deep analysis of competitive narrative landscape"""
        analysis = {
            'pairwise_comparisons': [],
            'narrative_themes': defaultdict(list),
            'differentiation_risks': [],
            'narrative_strengths': {}
        }

        brands_list = list(self.brands.keys())

        # Pairwise analysis
        for i, brand1 in enumerate(brands_list):
            for brand2 in brands_list[i+1:]:
                comparison = self.semantic_similarity_check(brand1, brand2)
                analysis['pairwise_comparisons'].append(comparison)

                if comparison['differentiation_risk'] == 'high':
                    analysis['differentiation_risks'].append({
                        'brands': [brand1, brand2],
                        'risk_score': comparison['similarity_score'],
                        'common_narratives': comparison['common_keywords']
                    })

        # Narrative themes
        for brand_name, brand in self.brands.items():
            keywords = self._extract_keywords(
                f"{brand.tagline} {brand.mission} {brand.promise} {brand.differentiation}"
            )
            analysis['narrative_themes'][brand_name] = list(keywords)

            # Calculate narrative strength (richness and distinctiveness)
            total_keywords = len(keywords)
            analysis['narrative_strengths'][brand_name] = {
                'keyword_count': total_keywords,
                'narrative_richness': 'rich' if total_keywords > 15 else 'moderate' if total_keywords > 8 else 'minimal'
            }

        return analysis

    def export_to_json(self, filepath: str) -> None:
        """Export all brands to JSON"""
        data = {
            'export_date': datetime.now().isoformat(),
            'total_brands': len(self.brands),
            'brands': [b.to_dict() for b in self.brands.values()],
            'analysis_history': self.analysis_history
        }
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)

    def export_to_csv(self, filepath: str) -> None:
        """Export brands to CSV"""
        if not self.brands:
            raise ValueError("No brands to export")

        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            fieldnames = [
                'name', 'tagline', 'mission', 'vision', 'about_us',
                'positioning', 'appeal', 'promise', 'differentiation'
            ]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for brand in self.brands.values():
                writer.writerow(brand.to_dict())

    def export_to_dataframe(self) -> pd.DataFrame:
        """Export brands as pandas DataFrame"""
        data = [b.to_dict() for b in self.brands.values()]
        df = pd.DataFrame(data)
        return df

    def export_similarity_matrix_csv(self, filepath: str) -> None:
        """Export similarity matrix to CSV"""
        matrix = self.similarity_matrix()
        brands_list = list(self.brands.keys())

        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            # Header row
            writer.writerow([''] + brands_list)
            # Data rows
            for brand1 in brands_list:
                row = [brand1]
                for brand2 in brands_list:
                    row.append(matrix[brand1][brand2])
                writer.writerow(row)

    def import_from_json(self, filepath: str) -> None:
        """Import brands from JSON"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        for brand_data in data.get('brands', []):
            brand = Brand.from_dict(brand_data)
            self.brands[brand.name] = brand
            self._record_action(f"Imported brand: {brand.name}")

    def import_from_csv(self, filepath: str) -> None:
        """Import brands from CSV"""
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                self.add_brand(**row)

    def generate_summary_report(self) -> str:
        """Generate a comprehensive text summary report"""
        report = []
        report.append("=" * 80)
        report.append("BRAND POSITIONING ANALYSIS REPORT")
        report.append("=" * 80)
        report.append(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Total Brands Analyzed: {len(self.brands)}")
        report.append("")

        # Positioning clusters
        report.append("POSITIONING CLUSTERS:")
        report.append("-" * 40)
        clusters = self.comparison_by_positioning()
        for pos, brands in clusters.items():
            report.append(f"\n{pos.upper()}: ({len(brands)} brands)")
            for brand in brands:
                report.append(f"  • {brand.name} ({brand.appeal.value})")
                if brand.promise:
                    promise_snippet = brand.promise[:60] + "..." if len(brand.promise) > 60 else brand.promise
                    report.append(f"    Promise: {promise_snippet}")

        # Appeal clusters
        report.append("\n\nAPPEAL TYPE DISTRIBUTION:")
        report.append("-" * 40)
        appeal_clusters = self.comparison_by_appeal()
        for appeal, brands in appeal_clusters.items():
            report.append(f"{appeal.upper()}: {len(brands)} brands - {', '.join([b.name for b in brands])}")

        # Positioning gaps
        report.append("\n\nPOSITIONING GAPS (Unoccupied Spaces):")
        report.append("-" * 40)
        gaps = self.find_positioning_gaps()
        if gaps:
            for pos, appeal in gaps:
                report.append(f"  • {pos.upper()} + {appeal.upper()}")
        else:
            report.append("  No unoccupied positioning spaces")

        # White space opportunities
        report.append("\n\nWHITE SPACE OPPORTUNITIES:")
        report.append("-" * 40)
        white_space = self.find_white_space_opportunities()
        if white_space['underserved_positioning']:
            report.append("  Underserved (single brand):")
            for pos, brand_name in white_space['underserved_positioning'].items():
                report.append(f"    • {pos}: {brand_name}")
        if white_space['high_competition_zones']:
            report.append("  High competition zones:")
            for zone in white_space['high_competition_zones']:
                report.append(f"    • {zone['positioning']}: {zone['brand_count']} brands")

        # Differentiation analysis
        report.append("\n\nDIFFERENTIATION ANALYSIS:")
        report.append("-" * 40)
        diff_analysis = self.differentiation_analysis()
        for pos, summary in diff_analysis['differentiation_summary'].items():
            report.append(f"\n{pos.upper()}:")
            report.append(f"  Status: {summary['status']} (Risk: {summary['risk_level']})")
            report.append(f"  Brands: {', '.join(summary['brands'])}")

        # Narrative richness
        report.append("\n\nNARRATIVE RICHNESS:")
        report.append("-" * 40)
        for brand in self.get_all_brands():
            word_count = brand.get_narrative_length()
            richness = "rich" if word_count > 100 else "moderate" if word_count > 50 else "minimal"
            report.append(f"  {brand.name}: {word_count} words ({richness})")

        report.append("\n" + "=" * 80)
        return "\n".join(report)

    def generate_competitive_report(self) -> str:
        """Generate competitive narrative analysis report"""
        report = []
        analysis = self.competitive_narrative_analysis()

        report.append("=" * 80)
        report.append("COMPETITIVE NARRATIVE ANALYSIS REPORT")
        report.append("=" * 80)
        report.append(f"Report Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")

        # Similarity matrix
        matrix = self.similarity_matrix()
        report.append("NARRATIVE SIMILARITY MATRIX:")
        report.append("-" * 40)
        brands_list = list(self.brands.keys())
        report.append(f"{'Brand':<20} " + " ".join([f"{b[:10]:<12}" for b in brands_list]))
        for b1 in brands_list:
            row = f"{b1:<20} "
            for b2 in brands_list:
                score = matrix[b1][b2]
                row += f"{score:<12.2f}"
            report.append(row)

        # Differentiation risks
        report.append("\n\nDIFFERENTIATION RISKS:")
        report.append("-" * 40)
        if analysis['differentiation_risks']:
            for risk in analysis['differentiation_risks']:
                report.append(f"\n{' vs '.join(risk['brands'])}")
                report.append(f"  Risk Score: {risk['risk_score']:.2f}")
                report.append(f"  Common Narratives: {', '.join(risk['common_narratives'])}")
        else:
            report.append("  No significant differentiation risks detected")

        # Narrative themes
        report.append("\n\nKEY NARRATIVE THEMES BY BRAND:")
        report.append("-" * 40)
        for brand_name, keywords in analysis['narrative_themes'].items():
            report.append(f"\n{brand_name}:")
            report.append(f"  Keywords ({len(keywords)}): {', '.join(list(keywords)[:10])}")

        # Narrative strengths
        report.append("\n\nNARRATIVE STRENGTH ASSESSMENT:")
        report.append("-" * 40)
        for brand_name, strength in analysis['narrative_strengths'].items():
            report.append(f"\n{brand_name}:")
            report.append(f"  Keyword Density: {strength['keyword_count']} unique keywords")
            report.append(f"  Richness: {strength['narrative_richness']}")

        report.append("\n" + "=" * 80)
        return "\n".join(report)

    def get_statistics(self) -> Dict:
        """Get comprehensive statistics about the brand portfolio"""
        stats = {
            'total_brands': len(self.brands),
            'positioning_distribution': {},
            'appeal_distribution': {},
            'avg_similarity': 0,
            'max_similarity': 0,
            'min_similarity': 0,
            'narrative_stats': {}
        }

        # Distribution stats
        for pos in PositioningCategory:
            count = len([b for b in self.brands.values() if b.positioning == pos])
            stats['positioning_distribution'][pos.value] = count

        for appeal in AppealType:
            count = len([b for b in self.brands.values() if b.appeal == appeal])
            stats['appeal_distribution'][appeal.value] = count

        # Similarity stats
        if len(self.brands) > 1:
            similarity_values = []
            matrix = self.similarity_matrix()
            for i, b1 in enumerate(self.brands.keys()):
                for j, b2 in enumerate(self.brands.keys()):
                    if i < j:
                        similarity_values.append(matrix[b1][b2])

            if similarity_values:
                stats['avg_similarity'] = round(sum(similarity_values) / len(similarity_values), 3)
                stats['max_similarity'] = round(max(similarity_values), 3)
                stats['min_similarity'] = round(min(similarity_values), 3)

        # Narrative stats
        word_counts = [b.get_narrative_length() for b in self.brands.values()]
        if word_counts:
            stats['narrative_stats'] = {
                'avg_words': round(sum(word_counts) / len(word_counts), 1),
                'max_words': max(word_counts),
                'min_words': min(word_counts)
            }

        return stats

    def print_statistics(self) -> None:
        """Print statistics in human-readable format"""
        stats = self.get_statistics()
        print("\n" + "=" * 60)
        print("PORTFOLIO STATISTICS")
        print("=" * 60)
        print(f"Total Brands: {stats['total_brands']}")
        print(f"\nPositioning Distribution:")
        for pos, count in stats['positioning_distribution'].items():
            print(f"  {pos}: {count}")
        print(f"\nAppeal Distribution:")
        for appeal, count in stats['appeal_distribution'].items():
            print(f"  {appeal}: {count}")
        if stats['avg_similarity'] > 0:
            print(f"\nSimilarity Metrics:")
            print(f"  Average: {stats['avg_similarity']}")
            print(f"  Maximum: {stats['max_similarity']}")
            print(f"  Minimum: {stats['min_similarity']}")
        if stats['narrative_stats']:
            print(f"\nNarrative Statistics:")
            print(f"  Average words: {stats['narrative_stats']['avg_words']}")
            print(f"  Max words: {stats['narrative_stats']['max_words']}")
            print(f"  Min words: {stats['narrative_stats']['min_words']}")
        print("=" * 60 + "\n")


# Example usage and demonstration
if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("BRAND POSITIONING ANALYZER - DEMONSTRATION")
    print("=" * 80 + "\n")

    # Initialize analyzer
    analyzer = BrandPositioningAnalyzer()

    # Add sample brands
    analyzer.add_brand(
        name="TechCorp",
        tagline="Innovation at Scale",
        mission="Build enterprise software solutions for global businesses",
        vision="Empower organizations through transformative technology",
        positioning="premium",
        appeal="functional",
        promise="Reliable, scalable enterprise solutions with 99.99% uptime",
        differentiation="Industry-leading uptime guarantee, 24/7 enterprise support, proven track record with Fortune 500 companies"
    )

    analyzer.add_brand(
        name="SwiftTech",
        tagline="Move Fast, Break Nothing",
        mission="Enable startup agility through accessible technology",
        vision="Every startup has access to enterprise-grade tools",
        positioning="value",
        appeal="hybrid",
        promise="Enterprise features at startup-friendly pricing",
        differentiation="Rapid implementation, no legacy baggage, developer-friendly API, transparent pricing"
    )

    analyzer.add_brand(
        name="LuxeDigital",
        tagline="Technology for the Discerning",
        mission="Deliver bespoke digital experiences to premium clients",
        vision="Set the global standard for digital excellence and craftsmanship",
        positioning="luxury",
        appeal="emotional",
        promise="Unparalleled craft, personalization, and white-glove service",
        differentiation="Handcrafted solutions, exclusive service, luxury brand partnerships, bespoke design"
    )

    analyzer.add_brand(
        name="ValuePlus",
        tagline="More for Less",
        mission="Democratize access to business tools",
        vision="Break down cost barriers to business software",
        positioning="mass",
        appeal="functional",
        promise="Essential business tools at accessible prices",
        differentiation="Low cost, easy implementation, broad feature set, community-driven development"
    )

    analyzer.add_brand(
        name="NicheFlow",
        tagline="Built for Specialists",
        mission="Create purpose-built tools for niche industries",
        vision="Become the leading platform for creative professionals",
        positioning="niche",
        appeal="emotional",
        promise="Purpose-built for creative workflows",
        differentiation="Industry-specific features, creative community, specialized integrations, designer-approved"
    )

    # Generate reports
    print("\n" + analyzer.generate_summary_report())
    print("\n" + analyzer.generate_competitive_report())

    # Print statistics
    analyzer.print_statistics()

    # Display matrices
    print("POSITIONING MATRIX:")
    print(json.dumps(analyzer.positioning_matrix(), indent=2))

    print("\n\nWHITE SPACE OPPORTUNITIES:")
    print(json.dumps(analyzer.find_white_space_opportunities(), indent=2, default=str))

    # Export examples
    analyzer.export_to_json("brands_analysis.json")
    analyzer.export_to_csv("brands_analysis.csv")
    analyzer.export_similarity_matrix_csv("similarity_matrix.csv")

    print("\n✓ Exports completed:")
    print("  - brands_analysis.json")
    print("  - brands_analysis.csv")
    print("  - similarity_matrix.csv\n")