#!/usr/bin/env python3
"""
test_retopology_expertise.py

Unit tests for retopology lexicon and expertise analysis modules.
Tests the BDD scenarios defined in the project requirements.
"""

import unittest
import os
import json
from retopology_lexicon import RetopoLexicon, load_retopology_lexicon
from expertise_analysis import ExpertiseAnalyzer, BEGINNER_THRESHOLD, INTERMEDIATE_THRESHOLD


class TestRetopoLexicon(unittest.TestCase):
    """Tests for the retopology lexicon loading and management."""

    @classmethod
    def setUpClass(cls):
        """Load the lexicon once for all tests."""
        cls.lexicon = load_retopology_lexicon()

    def test_lexicon_loads_successfully(self):
        """
        BDD: Given a file "retopology_dict.yaml" exists in the project root
        When I call the function "load_retopology_lexicon"
        Then the function returns a dictionary of canonical concept ids to RetopoConcept objects
        """
        self.assertIsInstance(self.lexicon, RetopoLexicon)
        self.assertGreater(len(self.lexicon.concepts), 0)
        self.assertGreater(len(self.lexicon.sections), 0)

    def test_all_sections_have_concepts(self):
        """
        BDD: At least one concept is loaded from each top-level section
        """
        # Check that we have the expected major sections
        expected_sections = [
            'topology_primitives',
            'loops_and_flow',
            'quality_and_resolution',
            'bad_topology_patterns',
            'retopo_operations_and_tools'
        ]

        for section in expected_sections:
            self.assertIn(section, self.lexicon.sections,
                         f"Section '{section}' should exist")
            concepts = self.lexicon.get_section(section)
            self.assertGreater(len(concepts), 0,
                             f"Section '{section}' should have at least one concept")

    def test_concept_structure(self):
        """
        BDD: Each RetopoConcept contains a section name, an id, and a non-empty list of variants
        """
        for concept_id, concept in self.lexicon.concepts.items():
            self.assertIsNotNone(concept.section)
            self.assertIsNotNone(concept.id)
            self.assertIsInstance(concept.variants, list)
            self.assertGreater(len(concept.variants), 0,
                             f"Concept '{concept_id}' should have at least one variant")

    def test_keyword_index_maps_variants_to_ids(self):
        """
        BDD: Build an index from surface forms to canonical ids
        Multiple variants for the same concept map to the same canonical id
        """
        # Test known mappings
        test_cases = {
            'edge loop': 'edge_loop',
            'loop': 'edge_loop',
            'edgeloop': 'edge_loop',
            'quad': 'quad',
            'quads': 'quad',
            'retopo': 'retopology',
            'retopology': 'retopology',
        }

        for variant, expected_id in test_cases.items():
            result = self.lexicon.lookup_keyword(variant)
            self.assertEqual(result, expected_id,
                           f"Variant '{variant}' should map to '{expected_id}'")

    def test_case_insensitive_lookup(self):
        """
        BDD: Variants that differ only by case are normalized to the same key
        """
        test_variants = ['EDGE LOOP', 'Edge Loop', 'edge loop', 'eDgE lOoP']

        results = [self.lexicon.lookup_keyword(v) for v in test_variants]

        # All should map to the same concept
        self.assertEqual(len(set(results)), 1,
                        "Case variants should all map to the same concept")
        self.assertEqual(results[0], 'edge_loop')

    def test_class_map_generated(self):
        """
        BDD: CLASS_MAP maps each integer class index to a unique canonical concept label
        """
        self.assertGreater(len(self.lexicon.class_map), 0)

        # Check that all indices are unique
        indices = list(self.lexicon.class_map.keys())
        self.assertEqual(len(indices), len(set(indices)),
                        "All CLASS_MAP indices should be unique")

        # Check that all labels are unique
        labels = list(self.lexicon.class_map.values())
        self.assertEqual(len(labels), len(set(labels)),
                        "All CLASS_MAP labels should be unique")

    def test_reverse_class_map(self):
        """
        BDD: There is a reverse mapping from canonical labels back to indexes
        """
        # Test that reverse mapping is consistent
        for idx, label in self.lexicon.class_map.items():
            reverse_idx = self.lexicon.reverse_class_map.get(label)
            self.assertEqual(idx, reverse_idx,
                           f"Reverse mapping for '{label}' should be consistent")


class TestExpertiseAnalyzer(unittest.TestCase):
    """Tests for the expertise analysis functionality."""

    @classmethod
    def setUpClass(cls):
        """Initialize the analyzer once for all tests."""
        cls.analyzer = ExpertiseAnalyzer()

    def test_analyzer_initializes(self):
        """Test that the analyzer initializes with a valid lexicon."""
        self.assertIsNotNone(self.analyzer.lexicon)
        self.assertGreater(len(self.analyzer.lexicon.concepts), 0)

    def test_detect_basic_vocabulary(self):
        """
        BDD: Given a video whose transcript contains words like "vertex", "edge", "quad", and "wireframe"
        When the expertise analysis module processes the transcript
        Then it counts occurrences of the corresponding canonical concepts
        And it produces a non-zero coverage for the "topology_primitives" section
        And it classifies the expertise at least as "beginner"
        """
        basic_text = """
        Today we're going to work with vertices, edges, and faces.
        We'll create some quads and triangles in our wireframe mesh.
        The polygons need to be properly connected.
        """

        report = self.analyzer.analyze_text(transcript=basic_text)

        # Should detect basic concepts
        self.assertGreater(report.unique_concepts, 0,
                          "Should detect at least one concept")

        # Should have topology_primitives coverage
        primitives_coverage = report.section_coverage.get('topology_primitives', 0.0)
        self.assertGreater(primitives_coverage, 0.0,
                          "Should have non-zero topology_primitives coverage")

        # Should be at least beginner level
        self.assertIn(report.expertise_level, ['beginner', 'intermediate', 'advanced'])

    def test_detect_advanced_vocabulary(self):
        """
        BDD: Given a video transcript that includes advanced terms
        When the expertise analysis module processes the transcript
        Then it detects multiple concepts from advanced sections
        And it reports a higher expertise score than for a basic transcript
        And it classifies the expertise as "advanced" or "intermediate"
        """
        advanced_text = """
        In this retopology tutorial, we'll set up a retopo cage with proper edge loops.
        Pay attention to edge flow, especially around deformation areas.
        Add support loops where needed and avoid pinching and stretching.
        Use shrinkwrap to project to the high poly surface.
        For facial topology, follow muscle flow patterns.
        Set up proper UV seams and we'll bake normal maps later.
        Watch out for poles and shading artifacts in your quad topology.
        Use panel loops for hard surface areas and floaters for details.
        ZRemesher can help but manual retopo gives better control.
        """

        report = self.analyzer.analyze_text(transcript=advanced_text)

        # Should detect many concepts
        self.assertGreater(report.unique_concepts, 10,
                          "Should detect multiple advanced concepts")

        # Should have coverage in advanced sections
        advanced_section_names = [
            'loops_and_flow',
            'bad_topology_patterns',
            'retopo_operations_and_tools',
            'organic_topology_patterns',
            'hard_surface_topology'
        ]

        advanced_coverage_count = sum(
            1 for section in advanced_section_names
            if report.section_coverage.get(section, 0.0) > 0.0
        )

        self.assertGreater(advanced_coverage_count, 2,
                          "Should have coverage in multiple advanced sections")

        # Should be intermediate or advanced
        self.assertIn(report.expertise_level, ['intermediate', 'advanced'],
                     "Advanced text should be classified as intermediate or advanced")

    def test_combine_multiple_sources(self):
        """
        BDD: Given a processed video has a Whisper transcript and BLIP-generated captions
        When the expertise analysis module runs
        Then it aggregates retopology concept counts across all available text sources
        """
        transcript = "We'll work on edge loops and retopology today."
        captions = [
            "A person working with quads and triangles",
            "The mesh shows proper edge flow",
            "Shrinkwrap modifier being applied"
        ]

        report = self.analyzer.analyze_text(
            transcript=transcript,
            captions=captions
        )

        # Should detect concepts from both sources
        self.assertGreater(report.unique_concepts, 0)
        self.assertGreater(report.total_mentions, 0)

        # Check that concepts from both sources are counted
        self.assertIn('edge_loop', report.concept_counts)

    def test_no_concepts_detected(self):
        """
        BDD: Given a video transcript that does not contain any retopology-related vocabulary
        When the expertise analysis module processes the transcript
        Then it reports zero counts for all retopology concepts
        And it assigns the lowest expertise level
        """
        generic_text = """
        This is a generic video about something unrelated to 3D modeling.
        We discuss various topics but nothing about topology or retopology.
        The weather is nice today and we enjoy the sunshine.
        """

        report = self.analyzer.analyze_text(transcript=generic_text)

        # Should detect no or very few concepts
        self.assertLessEqual(report.unique_concepts, 1,
                           "Should detect no or minimal concepts")

        # Should be unknown or beginner
        self.assertIn(report.expertise_level, ['unknown', 'beginner'])

    def test_expertise_level_thresholds(self):
        """
        Test that expertise level classification follows threshold rules.
        """
        # Test beginner: few basic concepts
        beginner_text = "vertex edge face quad"
        beginner_report = self.analyzer.analyze_text(transcript=beginner_text)

        self.assertLess(beginner_report.unique_concepts, BEGINNER_THRESHOLD)
        self.assertEqual(beginner_report.expertise_level, 'beginner')

    def test_report_json_serialization(self):
        """
        BDD: Test that expertise reports can be serialized to JSON
        """
        text = "edge loop quad topology retopo"
        report = self.analyzer.analyze_text(transcript=text)

        # Should be able to convert to dict
        report_dict = report.to_dict()
        self.assertIsInstance(report_dict, dict)

        # Should be able to convert to JSON
        report_json = report.to_json()
        self.assertIsInstance(report_json, str)

        # Should be valid JSON
        parsed = json.loads(report_json)
        self.assertEqual(parsed['expertise_level'], report.expertise_level)

    def test_section_coverage_calculation(self):
        """
        Test that section coverage is calculated correctly.
        """
        # Text with concepts from specific sections
        text = """
        vertex edge face quad triangle ngon wireframe
        """

        report = self.analyzer.analyze_text(transcript=text)

        # topology_primitives should have high coverage
        primitives_coverage = report.section_coverage.get('topology_primitives', 0.0)
        self.assertGreater(primitives_coverage, 0.5,
                          "Should have >50% topology_primitives coverage")

        # Other sections should have low or zero coverage
        loops_coverage = report.section_coverage.get('loops_and_flow', 0.0)
        self.assertLess(loops_coverage, 0.3,
                       "Should have low loops_and_flow coverage")


class TestErrorHandling(unittest.TestCase):
    """Tests for error handling and edge cases."""

    def test_missing_yaml_file(self):
        """
        BDD: Given the application starts without a valid "retopology_dict.yaml" file
        When the system attempts to load the retopology lexicon
        Then the application logs a clear error message
        And it does not crash with an unhandled exception
        """
        with self.assertRaises(FileNotFoundError) as context:
            RetopoLexicon(yaml_path="nonexistent_file.yaml")

        self.assertIn("not found", str(context.exception).lower())

    def test_empty_text_analysis(self):
        """Test that analyzing empty text doesn't crash."""
        analyzer = ExpertiseAnalyzer()

        report = analyzer.analyze_text(transcript="", captions=[], summary="")

        self.assertEqual(report.unique_concepts, 0)
        self.assertEqual(report.total_mentions, 0)
        self.assertEqual(report.expertise_level, 'unknown')


class TestIntegration(unittest.TestCase):
    """Integration tests for the complete workflow."""

    def test_end_to_end_workflow(self):
        """
        Test the complete workflow from loading lexicon to generating report.
        """
        # Load lexicon
        lexicon = load_retopology_lexicon()
        self.assertIsNotNone(lexicon)

        # Initialize analyzer
        analyzer = ExpertiseAnalyzer(lexicon=lexicon)
        self.assertIsNotNone(analyzer)

        # Analyze text
        text = """
        Complete retopology workflow with edge loops, support loops,
        and proper quad topology. Avoid pinching and use shrinkwrap.
        """

        report = analyzer.analyze_text(transcript=text)

        # Verify report structure
        self.assertIsNotNone(report.expertise_level)
        self.assertIsInstance(report.concept_counts, dict)
        self.assertIsInstance(report.section_coverage, dict)
        self.assertIsInstance(report.top_concepts, list)
        self.assertIsInstance(report.top_sections, list)

        # Save report
        test_report_path = "test_expertise_report.json"
        analyzer.save_report(report, test_report_path)
        self.assertTrue(os.path.exists(test_report_path))

        # Verify JSON is valid
        with open(test_report_path, 'r') as f:
            loaded_report = json.load(f)
            self.assertEqual(loaded_report['expertise_level'], report.expertise_level)

        # Clean up
        os.remove(test_report_path)


if __name__ == "__main__":
    # Run tests with verbose output
    unittest.main(verbosity=2)
