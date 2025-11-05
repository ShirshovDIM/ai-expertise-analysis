#!/usr/bin/env python3
"""
retopology_lexicon.py

Module for loading and managing the 3D retopology vocabulary
from retopology_dict.yaml. Provides structured access to concepts,
keyword indexing for text analysis, and CLASS_MAP generation.
"""

import os
from dataclasses import dataclass
from typing import Dict, List, Optional
import yaml


@dataclass
class RetopoConcept:
    """
    Represents a single retopology concept with its canonical ID,
    section, and variant surface forms.
    """
    section: str          # e.g., "loops_and_flow"
    id: str              # e.g., "edge_loop"
    variants: List[str]  # e.g., ["edge loop", "loop", "loop of edges"]

    def __repr__(self):
        return f"RetopoConcept(section='{self.section}', id='{self.id}', variants={len(self.variants)})"


class RetopoLexicon:
    """
    Main class for managing the retopology vocabulary.
    """

    def __init__(self, yaml_path: str = "retopology_dict.yaml"):
        """
        Initialize the lexicon from a YAML file.

        Args:
            yaml_path: Path to the retopology dictionary YAML file
        """
        self.yaml_path = yaml_path
        self.concepts: Dict[str, RetopoConcept] = {}
        self.sections: Dict[str, List[RetopoConcept]] = {}
        self.keyword_index: Dict[str, str] = {}
        self.class_map: Dict[int, str] = {}
        self.reverse_class_map: Dict[str, int] = {}

        self._load_lexicon()
        self._build_keyword_index()
        self._build_class_map()

    def _load_lexicon(self) -> None:
        """
        Load the YAML file and populate the concepts dictionary.

        Raises:
            FileNotFoundError: If the YAML file doesn't exist
            yaml.YAMLError: If the YAML is malformed
        """
        if not os.path.exists(self.yaml_path):
            raise FileNotFoundError(
                f"Retopology dictionary not found at: {self.yaml_path}\n"
                f"Please ensure retopology_dict.yaml exists in the project root."
            )

        try:
            with open(self.yaml_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
        except yaml.YAMLError as e:
            raise yaml.YAMLError(
                f"Error parsing retopology dictionary YAML: {e}"
            )

        if not data or not isinstance(data, dict):
            raise ValueError(
                f"Invalid retopology dictionary format. Expected a dict with sections."
            )

        # Parse each section
        for section_name, entries in data.items():
            if not isinstance(entries, list):
                continue

            self.sections[section_name] = []

            for entry in entries:
                if not isinstance(entry, dict):
                    continue

                concept_id = entry.get('id')
                variants = entry.get('variants', [])

                if not concept_id or not variants:
                    continue

                concept = RetopoConcept(
                    section=section_name,
                    id=concept_id,
                    variants=variants
                )

                self.concepts[concept_id] = concept
                self.sections[section_name].append(concept)

    def _build_keyword_index(self) -> None:
        """
        Build an index mapping lowercased variant strings to canonical concept IDs.
        This enables fast lookup when analyzing text.
        """
        for concept_id, concept in self.concepts.items():
            for variant in concept.variants:
                # Normalize to lowercase for case-insensitive matching
                normalized = variant.lower().strip()
                if normalized:
                    # Map variant to canonical ID
                    # If multiple concepts share a variant, last one wins
                    # (shouldn't happen in well-designed vocab)
                    self.keyword_index[normalized] = concept_id

    def _build_class_map(self) -> None:
        """
        Build a CLASS_MAP similar to the original YOLO mapping,
        but using retopology concepts instead.

        The mapping is deterministic: concepts are sorted by section name,
        then by concept ID within each section.
        """
        # Sort sections alphabetically for deterministic ordering
        sorted_sections = sorted(self.sections.keys())

        idx = 0
        for section_name in sorted_sections:
            # Sort concepts within section by ID
            sorted_concepts = sorted(
                self.sections[section_name],
                key=lambda c: c.id
            )

            for concept in sorted_concepts:
                # Use format "section/id" for clarity
                label = f"{section_name}/{concept.id}"
                self.class_map[idx] = label
                self.reverse_class_map[label] = idx
                idx += 1

    def get_concept(self, concept_id: str) -> Optional[RetopoConcept]:
        """
        Get a concept by its canonical ID.

        Args:
            concept_id: Canonical concept identifier

        Returns:
            RetopoConcept if found, None otherwise
        """
        return self.concepts.get(concept_id)

    def get_section(self, section_name: str) -> List[RetopoConcept]:
        """
        Get all concepts in a section.

        Args:
            section_name: Name of the section

        Returns:
            List of RetopoConcept objects in that section
        """
        return self.sections.get(section_name, [])

    def lookup_keyword(self, keyword: str) -> Optional[str]:
        """
        Look up a keyword and return its canonical concept ID.

        Args:
            keyword: The keyword to look up (case-insensitive)

        Returns:
            Canonical concept ID if found, None otherwise
        """
        normalized = keyword.lower().strip()
        return self.keyword_index.get(normalized)

    def get_all_section_names(self) -> List[str]:
        """
        Get all section names in the lexicon.

        Returns:
            List of section names
        """
        return list(self.sections.keys())

    def get_stats(self) -> Dict[str, int]:
        """
        Get statistics about the lexicon.

        Returns:
            Dictionary with counts of sections, concepts, and keywords
        """
        return {
            'sections': len(self.sections),
            'concepts': len(self.concepts),
            'keywords': len(self.keyword_index)
        }

    def __repr__(self):
        stats = self.get_stats()
        return (
            f"RetopoLexicon("
            f"sections={stats['sections']}, "
            f"concepts={stats['concepts']}, "
            f"keywords={stats['keywords']})"
        )


def load_retopology_lexicon(path: str = "retopology_dict.yaml") -> RetopoLexicon:
    """
    Convenience function to load the retopology lexicon.

    Args:
        path: Path to the YAML file

    Returns:
        Initialized RetopoLexicon object
    """
    return RetopoLexicon(yaml_path=path)


def build_keyword_index(lexicon: RetopoLexicon) -> Dict[str, str]:
    """
    Build a keyword index from a lexicon.
    This is a convenience accessor for the lexicon's internal keyword index.

    Args:
        lexicon: RetopoLexicon object

    Returns:
        Dictionary mapping lowercased variants to canonical IDs
    """
    return lexicon.keyword_index


# Example usage and testing
if __name__ == "__main__":
    print("Loading retopology lexicon...")

    try:
        lexicon = load_retopology_lexicon()
        print(f"✓ Loaded: {lexicon}")
        print()

        # Display section summary
        print("Sections:")
        for section_name in lexicon.get_all_section_names():
            concepts_in_section = len(lexicon.get_section(section_name))
            print(f"  - {section_name}: {concepts_in_section} concepts")
        print()

        # Test keyword lookup
        test_keywords = [
            "edge loop", "quad", "retopo", "shrinkwrap",
            "zremesher", "pinching", "normal baking"
        ]

        print("Keyword lookup tests:")
        for keyword in test_keywords:
            concept_id = lexicon.lookup_keyword(keyword)
            if concept_id:
                concept = lexicon.get_concept(concept_id)
                print(f"  '{keyword}' -> {concept.section}/{concept.id}")
            else:
                print(f"  '{keyword}' -> NOT FOUND")
        print()

        # Display CLASS_MAP sample
        print("CLASS_MAP sample (first 10 entries):")
        for idx in range(min(10, len(lexicon.class_map))):
            print(f"  {idx}: {lexicon.class_map[idx]}")
        print(f"  ... ({len(lexicon.class_map)} total entries)")

    except Exception as e:
        print(f"✗ Error: {e}")
