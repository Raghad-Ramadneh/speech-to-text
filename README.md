# 🎙️ Speech-to-Text Web Application

A comprehensive web-based speech-to-text application with real-time audio processing, multi-language support, and file upload capabilities.

## 📋 Features

### Core Features
- ✅ **Real-time Speech Recording** with visual audio level feedback
- ✅ **Speech-to-Text Conversion** using Google Speech Recognition API
- ✅ **Multi-language Support** (Arabic, English, Spanish, French, and more)
- ✅ **Audio File Upload** support for various formats
- ✅ **Automatic Audio Format Conversion** (WebM to WAV)
- ✅ **Fallback Recognition Systems** (Google + offline Sphinx)
- ✅ **Beautiful Responsive UI** with Arabic and English support
- ✅ **Enhanced Error Handling** with detailed feedback

### Supported Languages
- 🇸🇦 Arabic (Saudi Arabia, Egypt)
- 🇺🇸 English (US, UK)
- 🇪🇸 Spanish (Spain)
- 🇫🇷 French (France)
- 🇩🇪 German (Germany)
- 🇮🇹 Italian (Italy)
- 🇵🇹 Portuguese (Brazil)
- 🇷🇺 Russian (Russia)
- 🇯🇵 Japanese (Japan)
- 🇰🇷 Korean (South Korea)
- 🇨🇳 Chinese (Simplified)
- 🇮🇳 Hindi (India)

### Supported Audio Formats
- **Recording**: WebM (auto-converted to WAV)
- **Upload**: WAV, MP3, OGG, WebM, M4A
- **Processing**: 16kHz, mono, optimized for speech recognition

## 🚀 Installation Guide

### Prerequisites

1. **Python 3.8+** installed on your system
2. **pip** package manager
3. **Microphone access** for recording
4. **Internet connection** for Google Speech Recognition API

### Step 1: Clone the Repository
```bash
git clone https://github.com/raghad-ramadneh/speech-to-text.git
cd speech-to-text-project
```

### Step 2: Create Virtual Environment
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### Step 3: Install Python Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Install System Dependencies

#### For Windows:
```bash
# Install Microsoft Visual C++ Build Tools if not already installed
# PyAudio should install automatically with pip
# If issues occur:
pip install pipwin
pipwin install pyaudio
```

#### For macOS:
```bash
# Install portaudio and ffmpeg
brew install portaudio ffmpeg
pip install pyaudio pydub
```

#### For Ubuntu/Debian:
```bash
sudo apt-get update
sudo apt-get install python3-dev portaudio19-dev ffmpeg
pip install pyaudio pydub
```

### Step 5: Create Project Structure
```
speech-to-text-project/
│
├── app.py                    # Main Flask application
├── requirements.txt          # Python dependencies
├── README.md                # This documentation
├── .gitignore               # Git ignore file
│
├── templates/               # HTML templates
│   └── index.html          # Main web interface
│
├── uploads/                # Temporary audio files (auto-created)
```

Create required directories:
```bash
mkdir templates uploads
```

## 🏃‍♂️ Running the Application

### Development Mode
```bash
# Ensure virtual environment is activated
python app.py
```

The application will start on `http://localhost:5000`



## 📖 Usage Instructions

### Real-time Recording
1. **Select Language**: Choose your preferred language from the dropdown
2. **Grant Permissions**: Allow microphone access when prompted by browser
3. **Start Recording**: Click "بدء التسجيل" (Start Recording)
4. **Speak Clearly**: Talk into your microphone at normal volume
5. **Monitor Audio**: Watch the audio level indicator for feedback
6. **Stop Recording**: Click "إيقاف التسجيل" (Stop Recording)
7. **View Results**: Converted text appears in the output box

### File Upload
1. **Select File**: Click "رفع ملف صوتي" (Upload Audio File)
2. **Choose Audio**: Select audio file (max 16MB) from your device
3. **Wait for Processing**: System automatically converts and processes
4. **View Results**: Converted text appears in the output box

### Additional Features
- **Clear Text**: Remove all converted text with "مسح النص" button
- **Language Switching**: Change recognition language anytime
- **Copy Text**: Select and copy converted text for use elsewhere
- **Real-time Feedback**: Visual audio level monitoring during recording

## 🔧 API Endpoints

### POST /api/speech-to-text
Convert uploaded audio file to text
- **Parameters**: 
  - `audio` (file): Audio file to process
  - `language` (string): Target language code (e.g., 'en-US', 'ar-SA')
- **Response**: JSON with success status and converted text
- **Max File Size**: 16MB

### POST /api/live-speech-to-text  
Convert live recording to text
- **Parameters**: 
  - `audio` (file): WebM audio blob from recording
  - `language` (string): Target language code
- **Response**: JSON with success status and converted text
- **Features**: Automatic WebM to WAV conversion

### GET /api/supported-languages
Get list of supported languages
- **Response**: JSON object with language codes and display names
- **Usage**: Populate language dropdown dynamically


## 🔒 Security and Privacy

### Data Protection
- **Temporary Storage**: Audio files stored only during processing
- **Automatic Cleanup**: All temporary files deleted after conversion
- **No Persistence**: No audio data permanently stored on server
- **Privacy First**: Processing happens locally then discarded

### Security Measures
- **File Size Limits**: 16MB maximum upload size
- **Format Validation**: Only allowed audio formats accepted
- **Path Security**: Secure filename handling prevents path traversal
- **CORS Protection**: Cross-origin requests properly configured





## 🙏 Acknowledgments

- **Google Speech Recognition API**: Primary speech processing
- **SpeechRecognition Library**: Python speech recognition wrapper
- **Flask Framework**: Web application framework
- **Pydub Library**: Audio processing and conversion
- **Open Source Community**: Various libraries and tools used

---

**Made with ❤️ for the Cyber Internship Group Project**


