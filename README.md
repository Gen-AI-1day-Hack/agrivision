# AgriVision - AI-Powered Crop Disease Detection

AgriVision is an intelligent agricultural assistant that helps farmers detect and treat crop diseases using AI. Built with Google Gemini and ADK multi-agent architecture.

## Features

- **AI Disease Detection**: Upload crop images for instant disease identification
- **Multi-Agent System**: Specialized agents for vision and agronomy analysis
- **Treatment Recommendations**: Detailed step-by-step treatment plans
- **Modern UI**: Beautiful, responsive interface with instant results
- **Comprehensive Reports**: Disease analysis with severity, symptoms, and actionable advice

## Architecture

```
[Farmer] → [Flask App] → [Multi-Agent Orchestrator]
                              ├─ Vision Agent (Gemini - Disease Detection)
                              └─ Agronomy Agent (Treatment Recommendations)
```

## Installation

### Prerequisites
- Python 3.8+
- Google API Key (Gemini)

## Usage

1. **Upload Image**: Click or drag-and-drop a crop image
2. **Add Details** (Optional): Select crop type for better context
3. **Analyze**: Click "Analyze Crop" button
4. **View Results**: Get instant diagnosis and treatment recommendations

## Project Structure

```
AgriVision/
├── app.py                 # Flask application
├── config.py              # Configuration
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables
├── agents/
│   ├── __init__.py
│   ├── vision_agent.py    # Disease detection
│   ├── agronomy_agent.py  # Treatment recommendations
│   └── orchestrator.py    # Multi-agent coordinator
├── templates/
│   ├── base.html          # Base template
│   ├── index.html         # Main page
│   ├── about.html         # About page
│   └── history.html       # History page
├── uploads/               # Uploaded images (created automatically)
└── history/               # Diagnosis history (created automatically)
```

## Technology Stack

- **Backend**: Flask (Python)
- **AI**: Google Gemini 2.0 Flash
- **Multi-Agent**: Google ADK
- **Frontend**: HTML, TailwindCSS, JavaScript
- **Image Processing**: Pillow

## API Endpoints

- `GET /` - Main page
- `POST /upload` - Upload and analyze image
- `GET /about` - About page
- `GET /history` - Diagnosis history

## Development

### Adding New Agents
1. Create agent file in `agents/` directory
2. Implement agent logic
3. Register in `orchestrator.py`

### Testing
```bash
# Test with sample images
python -c "from agents.orchestrator import AgriOrchestrator; o = AgriOrchestrator(); print(o.process_image('test.jpg', {}))"
```

## Future Enhancements

- [ ] Cloud storage integration (GCS)
- [ ] Database for history (Firestore)
- [ ] SMS/WhatsApp notifications
- [ ] Mobile app (React Native)
- [ ] Offline mode
- [ ] Fine-tuned Gemini model
- [ ] Weather integration
- [ ] Crop calendar reminders

