# 3D Retopology Expertise Analysis

This document describes the 3D retopology expertise analysis features added to the video analyzer.

## Overview

This project is a specialized fork of [ai-powered-video-analyzer](https://github.com/arashsajjadi/ai-powered-video-analyzer) that focuses on analyzing the expertise level of 3D artists who create game-ready 3D models, with a particular emphasis on retopology vocabulary and techniques.

The analyzer processes video content (tutorials, talks, demonstrations) and evaluates the speaker's level of expertise in 3D game-ready modeling and retopology based on:

- **Speech content**: Whisper transcription of spoken words
- **Visual captions**: BLIP-generated descriptions of key frames
- **Domain vocabulary**: A comprehensive lexicon of 3D retopology terms

## Architecture

### Components

1. **retopology_dict.yaml**
   - Single source of truth for 3D retopology vocabulary
   - Organized into 13 semantic sections
   - Contains 75 concepts with 337 surface form variants

2. **retopology_lexicon.py**
   - Loads and manages the YAML vocabulary
   - Provides keyword indexing for text analysis
   - Generates domain-specific CLASS_MAP

3. **expertise_analysis.py**
   - Analyzes text for retopology concepts
   - Computes expertise scores and levels
   - Generates structured JSON reports

4. **video_processing_gui.py** (modified)
   - Integrated expertise analysis into video processing pipeline
   - Displays results in GUI and reports
   - Modified LLM prompts to focus on retopology expertise

## Vocabulary Sections

The `retopology_dict.yaml` file organizes concepts into these sections:

| Section | Description | Example Concepts |
|---------|-------------|------------------|
| **topology_primitives** | Basic building blocks | vertex, edge, face, quad, triangle |
| **loops_and_flow** | Edge loops and flow patterns | edge loop, edge ring, edge flow, support loop |
| **quality_and_resolution** | Mesh quality metrics | poly count, low poly, high poly, quad topology |
| **bad_topology_patterns** | Common topology problems | pinching, stretching, poles, shading artifacts |
| **retopo_operations_and_tools** | Retopology operations | shrinkwrap, snapping, knife tool, bridge, fill |
| **uv_and_baking_context** | UV and texture baking | UV mapping, UV seams, normal baking, AO baking |
| **organic_topology_patterns** | Organic modeling patterns | facial topology, muscle flow, joint topology |
| **hard_surface_topology** | Hard surface patterns | panel loops, edge control, floaters, booleans |
| **blender_specific_retopo** | Blender tools | RetopoFlow, F2 addon, poly build, shrinkwrap |
| **maya_specific_retopo** | Maya tools | Quad Draw, Make Live, modeling toolkit |
| **max_specific_retopo** | 3ds Max tools | Graphite Modeling, retopology tools, Freeform |
| **zbrush_specific_retopo** | ZBrush tools | ZRemesher, topology brush, Decimation Master |
| **other_tools_and_pipeline_terms** | Pipeline terms | Marmoset, Substance Painter, game engine, PBR, LODs |

## Expertise Levels

The analyzer classifies content into three expertise levels:

### Beginner
- **Criteria**: < 10 unique concepts mentioned
- **Characteristics**: Primarily basic primitives (vertex, edge, face, quad)
- **Topics**: Introduction to 3D modeling, basic mesh creation

### Intermediate
- **Criteria**: 10-30 unique concepts, mix of basic and advanced terms
- **Characteristics**: Understanding of edge loops, topology flow, basic retopology
- **Topics**: Retopology workflows, UV mapping, normal baking basics

### Advanced
- **Criteria**: > 30 unique concepts with high coverage of advanced sections
- **Characteristics**: Deep understanding of topology patterns, tools, and best practices
- **Topics**: Advanced retopology techniques, optimization, tool-specific workflows, pipeline integration

## Usage

### Running the Analyzer

The expertise analysis runs automatically as part of the video processing pipeline:

```bash
python video_processing_gui.py
```

1. Load a video file containing 3D modeling/retopology content
2. Configure transcription language (or use auto-detect)
3. Select a summarization model
4. Click "Start Processing"

### Output Files

After processing, the following files are generated:

- **report.txt**: Main text report with expertise analysis section
- **expertise_report.json**: Detailed JSON report with all metrics
- **video_description.txt**: LLM-generated narrative focused on retopology expertise
- **video_processing.log**: Detailed processing log

### JSON Report Structure

```json
{
  "expertise_level": "advanced",
  "unique_concepts": 24,
  "total_mentions": 36,
  "basic_concepts_count": 8,
  "advanced_concepts_count": 26,
  "concept_counts": {
    "edge_loop": 4,
    "retopology": 3,
    "edge_flow": 3,
    ...
  },
  "section_coverage": {
    "topology_primitives": 0.429,
    "loops_and_flow": 0.5,
    "organic_topology_patterns": 0.75,
    ...
  },
  "top_concepts": [
    ["edge_loop", 4],
    ["retopology", 3],
    ...
  ],
  "top_sections": [
    ["organic_topology_patterns", 0.75],
    ["hard_surface_topology", 0.6],
    ...
  ]
}
```

## Customization

### Adjusting Expertise Thresholds

Edit `expertise_analysis.py`:

```python
BEGINNER_THRESHOLD = 10      # < 10 unique concepts
INTERMEDIATE_THRESHOLD = 30  # 10-30 unique concepts
# >= 30 unique concepts = advanced
```

### Adding New Vocabulary

Edit `retopology_dict.yaml`:

```yaml
section_name:
  - id: new_concept_id
    variants:
      - primary term
      - alternative term
      - synonym
      - abbreviation
```

The lexicon will automatically reload on next run.

### Modifying LLM Prompts

Edit the prompt in `video_processing_gui.py` (line ~278):

```python
prompt = (
    '''
    You are an expert in 3D game-ready modeling and retopology...
    '''
)
```

## Testing

Run the unit tests:

```bash
python test_retopology_expertise.py
```

Tests cover:
- ✓ Lexicon loading and structure
- ✓ Keyword indexing and lookup
- ✓ Expertise classification logic
- ✓ Multiple text source combination
- ✓ JSON serialization
- ✓ Error handling

## Technical Details

### Text Processing

The analyzer uses the following approach:

1. **Tokenization**: Text is lowercased and split into words
2. **N-gram extraction**: 1-4 word phrases are extracted
3. **Keyword matching**: Each n-gram is checked against the keyword index
4. **Concept counting**: Matched concepts are counted by canonical ID
5. **Section aggregation**: Concept counts are grouped by section
6. **Scoring**: Expertise level is determined by heuristics

### Heuristic Rules

The expertise classification uses these rules:

```python
if unique_concepts < BEGINNER_THRESHOLD:
    return "beginner"

if unique_concepts >= INTERMEDIATE_THRESHOLD and advanced_coverage > 0.2:
    return "advanced"

if advanced_ratio > 0.6 and unique_concepts >= INTERMEDIATE_THRESHOLD:
    return "advanced"

return "intermediate"
```

### Performance

- **Lexicon loading**: ~10ms (one-time cost)
- **Text analysis**: ~5-20ms per 1000 words
- **Memory footprint**: ~5MB for lexicon data structures

## Limitations

1. **Context-free matching**: The analyzer doesn't understand context, only counts keyword occurrences
2. **False positives**: Common words like "edge" or "face" may match in non-3D contexts
3. **Language**: Currently only supports English vocabulary
4. **Tool-specific bias**: More coverage for Blender than other 3D tools

## Future Enhancements

Potential improvements:

- [ ] Context-aware analysis using embedding models
- [ ] Multi-language vocabulary support
- [ ] Sentiment analysis (positive vs negative mentions of bad topology)
- [ ] Temporal analysis (expertise progression over time)
- [ ] Visual topology detection using computer vision
- [ ] Integration with specific 3D tool plugins

## References

- **Original Project**: [ai-powered-video-analyzer](https://github.com/arashsajjadi/ai-powered-video-analyzer)
- **Whisper**: [OpenAI Whisper](https://github.com/openai/whisper)
- **BLIP**: [Salesforce BLIP](https://github.com/salesforce/BLIP)
- **YOLO**: [Ultralytics YOLO](https://github.com/ultralytics/ultralytics)

## License

This project maintains the MIT License from the upstream project.

## Contributing

To contribute to the vocabulary or analysis logic:

1. Fork the repository
2. Add/modify entries in `retopology_dict.yaml`
3. Update tests in `test_retopology_expertise.py`
4. Submit a pull request

For vocabulary additions, please include:
- Clear canonical ID
- Multiple surface form variants
- Assignment to appropriate section
- Test cases demonstrating usage
