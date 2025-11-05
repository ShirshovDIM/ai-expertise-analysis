#!/usr/bin/env python3
"""
expertise_analysis.py

Module for analyzing 3D retopology expertise based on textual content
from video transcripts, captions, and other sources.
"""

import re
import json
from typing import Dict, List, Tuple, Optional
from collections import Counter, defaultdict
from dataclasses import dataclass, asdict

from retopology_lexicon import RetopoLexicon, load_retopology_lexicon


# Configurable expertise scoring thresholds
BEGINNER_THRESHOLD = 10      # < 10 unique concepts
INTERMEDIATE_THRESHOLD = 30  # 10-30 unique concepts
# >= 30 unique concepts = advanced


@dataclass
class ExpertiseReport:
    """
    Structured report of retopology expertise analysis.
    """
    expertise_level: str                        # "beginner", "intermediate", "advanced"
    unique_concepts: int                        # Number of distinct concepts mentioned
    total_mentions: int                         # Total count of all concept mentions
    concept_counts: Dict[str, int]             # concept_id -> count
    section_coverage: Dict[str, float]         # section -> coverage ratio (0.0-1.0)
    top_concepts: List[Tuple[str, int]]        # Top N concepts by frequency
    top_sections: List[Tuple[str, float]]      # Top N sections by coverage
    advanced_concepts_count: int               # Count of advanced concepts mentioned
    basic_concepts_count: int                  # Count of basic concepts mentioned

    def to_dict(self):
        """Convert to dictionary for JSON serialization."""
        return asdict(self)

    def to_json(self, indent=2):
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=indent)


class ExpertiseAnalyzer:
    """
    Main class for analyzing retopology expertise from text.
    """

    def __init__(self, lexicon: Optional[RetopoLexicon] = None):
        """
        Initialize the analyzer with a retopology lexicon.

        Args:
            lexicon: RetopoLexicon instance. If None, loads default.
        """
        self.lexicon = lexicon if lexicon else load_retopology_lexicon()

        # Define which sections are considered "basic" vs "advanced"
        self.basic_sections = {
            'topology_primitives',
            'quality_and_resolution'
        }

        self.advanced_sections = {
            'loops_and_flow',
            'bad_topology_patterns',
            'retopo_operations_and_tools',
            'uv_and_baking_context',
            'organic_topology_patterns',
            'hard_surface_topology'
        }

    def tokenize_text(self, text: str) -> List[str]:
        """
        Tokenize text into normalized words and phrases.

        Args:
            text: Input text to tokenize

        Returns:
            List of normalized tokens
        """
        if not text:
            return []

        # Normalize: lowercase, handle punctuation
        text = text.lower()

        # Replace punctuation with spaces (except hyphens in compound words)
        text = re.sub(r'[^\w\s-]', ' ', text)

        # Split into words
        words = text.split()

        return words

    def extract_ngrams(self, tokens: List[str], max_n: int = 4) -> List[str]:
        """
        Extract n-grams from tokens (for matching multi-word phrases).

        Args:
            tokens: List of word tokens
            max_n: Maximum n-gram size

        Returns:
            List of n-gram strings
        """
        ngrams = []

        for n in range(1, max_n + 1):
            for i in range(len(tokens) - n + 1):
                ngram = ' '.join(tokens[i:i+n])
                ngrams.append(ngram)

        return ngrams

    def find_concepts_in_text(self, text: str) -> Counter:
        """
        Find all retopology concepts mentioned in text.

        Args:
            text: Input text to analyze

        Returns:
            Counter mapping concept IDs to their occurrence counts
        """
        tokens = self.tokenize_text(text)
        ngrams = self.extract_ngrams(tokens, max_n=4)

        concept_counts = Counter()

        # Check each n-gram against the keyword index
        for ngram in ngrams:
            concept_id = self.lexicon.lookup_keyword(ngram)
            if concept_id:
                concept_counts[concept_id] += 1

        return concept_counts

    def analyze_text(
        self,
        transcript: str = "",
        captions: List[str] = None,
        summary: str = ""
    ) -> ExpertiseReport:
        """
        Analyze one or more text sources for retopology expertise.

        Args:
            transcript: Whisper transcript text
            captions: List of BLIP image captions
            summary: Optional LLM-generated summary

        Returns:
            ExpertiseReport with analysis results
        """
        # Combine all text sources
        all_text = transcript + " "

        if captions:
            all_text += " ".join(captions) + " "

        if summary:
            all_text += summary

        # Find all concept mentions
        concept_counts = self.find_concepts_in_text(all_text)

        # Calculate metrics
        unique_concepts = len(concept_counts)
        total_mentions = sum(concept_counts.values())

        # Section coverage: for each section, ratio of concepts mentioned
        section_coverage = self._calculate_section_coverage(concept_counts)

        # Top concepts and sections
        top_concepts = concept_counts.most_common(10)
        top_sections = sorted(
            section_coverage.items(),
            key=lambda x: x[1],
            reverse=True
        )[:10]

        # Count basic vs advanced concepts
        basic_count = self._count_concepts_in_sections(
            concept_counts, self.basic_sections
        )
        advanced_count = self._count_concepts_in_sections(
            concept_counts, self.advanced_sections
        )

        # Determine expertise level
        expertise_level = self._determine_expertise_level(
            unique_concepts, basic_count, advanced_count, section_coverage
        )

        # Build report
        report = ExpertiseReport(
            expertise_level=expertise_level,
            unique_concepts=unique_concepts,
            total_mentions=total_mentions,
            concept_counts=dict(concept_counts),
            section_coverage=section_coverage,
            top_concepts=top_concepts,
            top_sections=top_sections,
            advanced_concepts_count=advanced_count,
            basic_concepts_count=basic_count
        )

        return report

    def _calculate_section_coverage(
        self, concept_counts: Counter
    ) -> Dict[str, float]:
        """
        Calculate coverage ratio for each section.

        Args:
            concept_counts: Counter of concept IDs to counts

        Returns:
            Dict mapping section names to coverage ratios (0.0-1.0)
        """
        section_coverage = {}

        for section_name in self.lexicon.get_all_section_names():
            section_concepts = self.lexicon.get_section(section_name)
            total_in_section = len(section_concepts)

            if total_in_section == 0:
                section_coverage[section_name] = 0.0
                continue

            # Count how many concepts from this section were mentioned
            mentioned = sum(
                1 for concept in section_concepts
                if concept.id in concept_counts
            )

            coverage = mentioned / total_in_section
            section_coverage[section_name] = round(coverage, 3)

        return section_coverage

    def _count_concepts_in_sections(
        self, concept_counts: Counter, sections: set
    ) -> int:
        """
        Count total mentions of concepts belonging to specific sections.

        Args:
            concept_counts: Counter of concept IDs to counts
            sections: Set of section names to include

        Returns:
            Total count of mentions
        """
        count = 0

        for concept_id, freq in concept_counts.items():
            concept = self.lexicon.get_concept(concept_id)
            if concept and concept.section in sections:
                count += freq

        return count

    def _determine_expertise_level(
        self,
        unique_concepts: int,
        basic_count: int,
        advanced_count: int,
        section_coverage: Dict[str, float]
    ) -> str:
        """
        Determine expertise level based on heuristics.

        Args:
            unique_concepts: Number of distinct concepts mentioned
            basic_count: Mentions of basic concepts
            advanced_count: Mentions of advanced concepts
            section_coverage: Coverage ratios per section

        Returns:
            Expertise level string: "beginner", "intermediate", or "advanced"
        """
        if unique_concepts == 0:
            return "unknown"

        # Calculate advanced section coverage
        advanced_coverage = sum(
            section_coverage.get(section, 0.0)
            for section in self.advanced_sections
        ) / len(self.advanced_sections)

        # Heuristic rules:
        # 1. Fewer than BEGINNER_THRESHOLD unique concepts -> beginner
        if unique_concepts < BEGINNER_THRESHOLD:
            return "beginner"

        # 2. More than INTERMEDIATE_THRESHOLD concepts AND good advanced coverage -> advanced
        if unique_concepts >= INTERMEDIATE_THRESHOLD and advanced_coverage > 0.2:
            return "advanced"

        # 3. High ratio of advanced to basic mentions -> advanced
        if advanced_count > 0 and basic_count > 0:
            advanced_ratio = advanced_count / (basic_count + advanced_count)
            if advanced_ratio > 0.6 and unique_concepts >= INTERMEDIATE_THRESHOLD:
                return "advanced"

        # 4. Otherwise -> intermediate
        return "intermediate"

    def save_report(self, report: ExpertiseReport, filepath: str) -> None:
        """
        Save an expertise report to a JSON file.

        Args:
            report: ExpertiseReport to save
            filepath: Output file path
        """
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(report.to_json())

    def print_report_summary(self, report: ExpertiseReport) -> None:
        """
        Print a human-readable summary of the report.

        Args:
            report: ExpertiseReport to summarize
        """
        print("\n" + "=" * 60)
        print("3D RETOPOLOGY EXPERTISE ANALYSIS")
        print("=" * 60)
        print(f"Expertise Level:       {report.expertise_level.upper()}")
        print(f"Unique Concepts:       {report.unique_concepts}")
        print(f"Total Mentions:        {report.total_mentions}")
        print(f"Basic Concepts:        {report.basic_concepts_count}")
        print(f"Advanced Concepts:     {report.advanced_concepts_count}")
        print()

        print("Top 5 Concepts:")
        for concept_id, count in report.top_concepts[:5]:
            concept = self.lexicon.get_concept(concept_id)
            section = concept.section if concept else "unknown"
            print(f"  - {concept_id:<30} ({section}): {count}")
        print()

        print("Top 5 Sections by Coverage:")
        for section_name, coverage in report.top_sections[:5]:
            percentage = coverage * 100
            print(f"  - {section_name:<35} {percentage:.1f}%")
        print("=" * 60 + "\n")


# Example usage and testing
if __name__ == "__main__":
    print("Initializing Expertise Analyzer...")

    analyzer = ExpertiseAnalyzer()
    print(f"✓ Loaded lexicon: {analyzer.lexicon}")
    print()

    # Test with synthetic transcripts
    print("Test 1: Beginner-level transcript")
    beginner_text = """
    Today I'm going to show you the basics of 3D modeling.
    We'll start with a cube and add some vertices and edges.
    You can see the faces here, and we'll work with quads and triangles.
    The wireframe shows all the polygons in the mesh.
    """
    report1 = analyzer.analyze_text(transcript=beginner_text)
    analyzer.print_report_summary(report1)

    print("\nTest 2: Advanced-level transcript")
    advanced_text = """
    In this tutorial, we'll do a complete retopology workflow.
    First, set up your retopo cage and use shrinkwrap to project to the high poly surface.
    Pay attention to edge loops and edge flow, especially around deformation areas.
    Add support loops where you need sharper edges, and make sure to avoid pinching.
    For the face, follow proper facial topology with muscle flow patterns.
    We'll also set up UV seams and bake normal maps in Marmoset.
    Use quad topology throughout, and watch out for poles and shading artifacts.
    Tools like ZRemesher can help, but manual retopo gives you better control.
    Don't forget to add panel loops for hard surface areas and use floaters for details.
    """
    report2 = analyzer.analyze_text(transcript=advanced_text)
    analyzer.print_report_summary(report2)

    # Save report to JSON
    print("\nSaving advanced report to expertise_report.json...")
    analyzer.save_report(report2, "expertise_report.json")
    print("✓ Report saved.")
