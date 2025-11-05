# 3D Retopology Expertise Analyzer

### **📝 Understanding This Project**

This is a specialized video analysis tool focused on **evaluating 3D game-ready modeling and retopology expertise** in video content such as tutorials, talks, and demonstrations.

Built on top of [ai-powered-video-analyzer](https://github.com/arashsajjadi/ai-powered-video-analyzer), this fork combines powerful AI models for video analysis with a comprehensive domain-specific vocabulary of 3D retopology terms to automatically assess the expertise level of speakers.

**What makes this unique?**

- Analyzes **3D modeling tutorial videos** to determine expertise level (beginner, intermediate, advanced)
- Detects and counts **75+ retopology concepts** across 13 specialized categories
- Recognizes terminology from **Blender, Maya, 3ds Max, ZBrush**, and other 3D tools
- Identifies discussion of **topology best practices** and common problems
- Generates **structured expertise reports** with detailed concept analysis
- Works **completely offline** for privacy and independence

**Use cases:**

- **Evaluate tutorial quality** before watching lengthy videos
- **Assess speaker expertise** for hiring or collaboration
- **Catalog video libraries** by technical depth
- **Research retopology education** and terminology usage
- **Track learning progression** across multiple videos

---

## 📌 **Key Features**

### Core Video Analysis
✅ **Fully Offline** – No internet required after initial model downloads
✅ **Speech Transcription** – Converts spoken words into text with **Whisper**
✅ **Scene Description** – Generates image captions with **BLIP**
✅ **Object Detection** – Identifies objects with **YOLO**
✅ **Audio Event Detection** – Recognizes sounds using **PANNs**
✅ **AI Summarization** – Uses **LLMs (via Ollama)** to create retopology-focused summaries
✅ **Multi-language Support** – Transcription in English, Persian, and more

### 3D Retopology Expertise Analysis
✅ **Domain-Specific Vocabulary** – 75 concepts across 13 categories (topology primitives, edge loops, tools, etc.)
✅ **Automatic Expertise Classification** – Beginner, Intermediate, or Advanced
✅ **Concept Detection** – Identifies mentions of edge loops, support loops, shrinkwrap, ZRemesher, etc.
✅ **Section Coverage Analysis** – Tracks coverage across organic, hard-surface, and tool-specific topics
✅ **Structured JSON Reports** – Detailed metrics and statistics for programmatic access
✅ **Comprehensive Testing** – 18 unit tests covering all analysis scenarios
✅ **Easy Customization** – YAML-based vocabulary for easy extension

### User Interface
✅ **Graphical User Interface (GUI)** – Simple and intuitive **Tkinter-based** interface
✅ **Detailed Logging** – Complete processing logs for debugging and analysis
✅ **Multiple Output Formats** – Text reports, JSON data, annotated videos  

---

## 🚀 **Quick Start**

### Prerequisites
- Python 3.8+
- GPU with CUDA support (recommended for faster processing)
- ~20GB disk space for AI models

### Installation

#### 1️⃣ Install Python Dependencies

Using Conda (recommended):
```bash
conda install --file conda_requirements.txt
pip install pyyaml  # For retopology vocabulary loading
```

Using Pip:
```bash
pip install -r pip_requirements.txt
pip install pyyaml
```

Note: The `pip_requirements.txt` file may need to be created. Essential packages include:
- torch, torchvision
- opencv-python
- ultralytics (YOLO)
- transformers (BLIP)
- openai-whisper
- panns-inference
- moviepy
- librosa, soundfile
- pillow
- pytesseract
- ollama
- pyyaml

---

### 2️⃣ Install **Ollama** (For AI Summarization)

#### Linux / macOS:
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

#### Windows (PowerShell):
```powershell
iwr -useb https://ollama.com/install.ps1 | iex
```

---

### 3️⃣ Download Required AI Models

#### 🔹 Ollama LLMs:
```bash
ollama pull phi4:latest
ollama pull partai/dorna-llama3:latest
ollama pull qwen:14b
```

#### 🔹 YOLO (Object Detection)
- Download from **[YOLOv8 weights](https://github.com/ultralytics/ultralytics)**  
- Save in the **project directory**.

#### 🔹 Whisper (Speech-to-Text)
```python
import whisper
whisper.load_model("large-v2")
```

#### 🔹 BLIP (Image Captioning)
Automatically downloaded when used.

#### 🔹 PANNs (Audio Analysis)
- Download **`cnn14.pth`** from:  
  **[PANNs GitHub Repository](https://github.com/qiuqiangkong/audioset_tagging_cnn)**  
- Place it in:  
  ```plaintext
  models/cnn14.pth
  ```

---

### 4️⃣ **Windows Users Only** – Setup **Tesseract OCR**
- Install **Tesseract OCR** from:  
  [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki)
- Set the path in `pytesseract.pytesseract.tesseract_cmd`.

---

## 🎬 **How to Use the 3D Retopology Expertise Analyzer**

### **Run via GUI (Recommended)**
```bash
python video_processing_gui.py
```

**Steps:**
1. 📁 **Load a video** – Select a 3D modeling/retopology tutorial or talk
2. 🗣️ **Choose transcription language** – Auto-detect or select specific language
3. 🔮 **Pick an AI model for summarization** – Choose from available Ollama models
4. ⚙️ **Configure options** – Set sample rate, choose to save annotated video
5. ▶️ **Click "Start Processing"** – Sit back and wait for analysis

**Output Files:**
- `report.txt` – Complete analysis including expertise section
- `expertise_report.json` – Structured JSON with all metrics
- `video_description.txt` – LLM narrative focused on retopology expertise
- `video_processing.log` – Detailed processing log
- `[video]_annotated.mp4` – Annotated video with captions (if enabled)

### **Run Tests**
Verify the installation and expertise analysis:
```bash
python test_retopology_expertise.py
```

All 18 tests should pass, confirming:
- ✓ Lexicon loads correctly (75 concepts, 337 keywords)
- ✓ Expertise classification works (beginner/intermediate/advanced)
- ✓ JSON reports are generated properly
- ✓ Multiple text sources combine correctly



---

## 📚 **Project Structure**

```
├── video_processing_gui.py       # Main GUI application (modified with expertise analysis)
├── retopology_dict.yaml          # Domain vocabulary (75 concepts, 337 variants)
├── retopology_lexicon.py         # Vocabulary loader and manager
├── expertise_analysis.py         # Expertise classification engine
├── test_retopology_expertise.py  # Unit tests (18 test cases)
├── RETOPOLOGY_EXPERTISE.md       # Detailed documentation
├── README.md                     # This file
└── conda_requirements.txt        # Package dependencies
```

**Key Files:**
- `retopology_dict.yaml` – Single source of truth for 3D retopology vocabulary
- `expertise_analysis.py` – Core analysis logic and scoring heuristics
- `RETOPOLOGY_EXPERTISE.md` – Complete technical documentation

For detailed technical information, see **[RETOPOLOGY_EXPERTISE.md](RETOPOLOGY_EXPERTISE.md)**.

---

## 🖥 **System Requirements**
🔹 **Recommended GPU:** NVIDIA RTX 3060 / 3070 or higher  
🔹 **RAM:** Minimum **16GB**, recommended **32GB**  
🔹 **Disk Space:** At least **20GB** free for models  

---

## 🔍 **How This Works (Step-by-Step)**

### Video Processing Pipeline
1️⃣ **Extracts audio** from the video
2️⃣ **Transcribes speech** using Whisper (multilingual)
3️⃣ **Generates captions** for key frames using BLIP
4️⃣ **Detects objects** using YOLO (optional)
5️⃣ **Identifies sound events** using PANNs (optional)

### Expertise Analysis Pipeline
6️⃣ **Loads retopology vocabulary** from YAML (75 concepts, 337 variants)
7️⃣ **Analyzes transcript & captions** for retopology concepts
8️⃣ **Counts concept occurrences** by canonical ID
9️⃣ **Calculates section coverage** across 13 topic areas
🔟 **Determines expertise level** using heuristic rules
1️⃣1️⃣ **Generates structured reports** in text and JSON formats

### LLM Summarization
1️⃣2️⃣ **Summarizes with context** using Ollama LLM focused on retopology expertise

---

## 💡 **Why Focus on Retopology?**

**Retopology** is a critical but often overlooked skill in 3D game-ready asset creation. The quality of topology directly impacts:

- **Animation & Deformation** – Proper edge loops enable clean character animation
- **Real-time Performance** – Optimized poly count for game engines
- **Visual Quality** – Clean topology prevents shading artifacts
- **UV Mapping & Texturing** – Good topology makes unwrapping easier
- **Normal Map Baking** – Clean low-poly cages produce better normal maps

### The Challenge

Assessing retopology expertise is difficult:
- **Time-consuming** – Tutorials can be 1-4 hours long
- **Inconsistent quality** – Hard to gauge depth before watching
- **Scattered knowledge** – Terms vary by tool (Blender vs Maya vs ZBrush)
- **Mixed skill levels** – Videos often don't clearly indicate target audience

### The Solution

This tool automatically:
- **Classifies expertise level** in seconds instead of hours
- **Identifies specific concepts** discussed (edge loops, shrinkwrap, ZRemesher, etc.)
- **Reveals topic coverage** (organic vs hard-surface, tools used)
- **Enables search & filtering** of video libraries by expertise metrics

---

## 🤝 **Contributing**

Contributions are welcome! Areas for improvement:

- **Vocabulary expansion** – Add more concepts to `retopology_dict.yaml`
- **Better heuristics** – Improve expertise classification logic
- **New features** – Context-aware analysis, temporal tracking, etc.
- **Bug fixes** – Report issues and submit PRs
- **Documentation** – Improve guides and examples

---

## 📜 **License**

Licensed under the **MIT License** (same as upstream project).

---

## 🙌 **Acknowledgments**

### Upstream Project
This project is a specialized fork of **[ai-powered-video-analyzer](https://github.com/arashsajjadi/ai-powered-video-analyzer)** by **Arash Sajjadi**.

The original project provides the foundation for video processing, model integration, and GUI. This fork adds domain-specific retopology expertise analysis on top of that excellent base.

### AI Models & Tools
- **[Ultralytics](https://github.com/ultralytics/ultralytics)** – YOLO object detection
- **[OpenAI](https://github.com/openai/whisper)** – Whisper speech recognition
- **[Salesforce](https://github.com/salesforce/BLIP)** – BLIP image captioning
- **[Hugging Face](https://huggingface.co/)** – Model hosting and transformers
- **[Ollama](https://ollama.com/)** – Local LLM inference
- **[PANNs](https://github.com/qiuqiangkong/audioset_tagging_cnn)** – Audio event detection

### Research & Mentorship
Special thanks to **Dr. Mark Eramian** and the **Image Lab at the University of Saskatchewan** for their contributions to computer vision research and education.

---

### **✨ About This Fork**

This specialized fork focuses on **3D retopology expertise analysis** for game-ready asset creation. While the upstream project is a general-purpose video analyzer, this version:

- ✅ Detects 75+ retopology-specific concepts
- ✅ Classifies expertise levels automatically
- ✅ Provides structured JSON reports
- ✅ Supports multiple 3D tools (Blender, Maya, Max, ZBrush)
- ✅ Includes comprehensive test suite

**Use the original project** if you need general video analysis.
**Use this fork** if you're analyzing 3D modeling/retopology content.

---

## 📖 References
For more details on the AI models used in this project, see:

- **YOLOv11 (Object Detection)**: A state-of-the-art real-time detection model with improved feature extraction and efficiency.  
  *Khanam, R., & Hussain, M. (2024).* [arXiv:2410.17725](https://arxiv.org/abs/2410.17725)

- **Whisper (Speech Recognition)**: A robust model for multilingual speech-to-text conversion.  
  *Radford, A., et al. (2022).* [arXiv:2212.04356](https://arxiv.org/abs/2212.04356)

- **BLIP (Image Captioning)**: A vision-language model that generates natural language descriptions of images.  
  *Li, J., et al. (2022).* [arXiv:2201.12086](https://arxiv.org/abs/2201.12086)

- **PANNs (Audio Event Detection)**: A neural network designed to recognize environmental sounds and music.  
  *Kong, Q., et al. (2020).* IEEE/ACM Transactions on Audio, Speech, and Language Processing.  




