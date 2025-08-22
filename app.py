from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import speech_recognition as sr
import io
import os
import tempfile
from werkzeug.utils import secure_filename
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configuration
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'wav', 'mp3', 'ogg', 'webm', 'm4a'}

# Create upload folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize speech recognizer
recognizer = sr.Recognizer()

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Serve the main HTML page"""
    return render_template('index.html')

@app.route('/api/speech-to-text', methods=['POST'])
def speech_to_text():
    """Convert uploaded audio file to text"""
    try:
        # Check if file is in request
        if 'audio' not in request.files:
            return jsonify({'error': 'No audio file provided'}), 400
        
        file = request.files['audio']
        language = request.form.get('language', 'en-US')
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if file and allowed_file(file.filename):
            # Save uploaded file temporarily
            filename = secure_filename(file.filename)
            temp_path = os.path.join(UPLOAD_FOLDER, filename)
            file.save(temp_path)
            
            try:
                # Load audio file
                with sr.AudioFile(temp_path) as source:
                    # Adjust for ambient noise
                    recognizer.adjust_for_ambient_noise(source, duration=0.2)
                    # Record audio
                    audio = recognizer.record(source)
                
                # Convert speech to text
                text = recognize_speech(audio, language)
                
                # Clean up temporary file
                os.remove(temp_path)
                
                return jsonify({
                    'success': True,
                    'text': text,
                    'language': language
                })
                
            except Exception as e:
                # Clean up temporary file in case of error
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                raise e
                
        else:
            return jsonify({'error': 'Invalid file type'}), 400
            
    except sr.UnknownValueError:
        return jsonify({'error': 'Could not understand the audio'}), 400
    except sr.RequestError as e:
        logger.error(f"Speech recognition service error: {e}")
        return jsonify({'error': 'Speech recognition service unavailable'}), 500
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return jsonify({'error': 'An unexpected error occurred'}), 500

@app.route('/api/live-speech-to-text', methods=['POST'])
def live_speech_to_text():
    """Convert live audio data to text"""
    try:
        # Get audio data from request
        audio_data = request.files.get('audio')
        language = request.form.get('language', 'en-US')
        
        if not audio_data:
            return jsonify({'error': 'No audio data provided'}), 400
        
        # Create temporary file with proper extension
        temp_path = None
        try:
            # Save as WebM first, then convert to WAV
            with tempfile.NamedTemporaryFile(delete=False, suffix='.webm') as temp_file:
                audio_data.save(temp_file.name)
                webm_path = temp_file.name
            
            # Convert WebM to WAV using pydub
            from pydub import AudioSegment
            try:
                # Load the WebM audio
                audio_segment = AudioSegment.from_file(webm_path, format="webm")
                
                # Convert to WAV format with proper settings
                wav_path = webm_path.replace('.webm', '.wav')
                audio_segment.export(wav_path, format="wav", parameters=["-ac", "1", "-ar", "16000"])
                
                temp_path = wav_path
                
                # Clean up original WebM file
                os.remove(webm_path)
                
            except Exception as convert_error:
                logger.warning(f"WebM conversion failed: {convert_error}")
                # Try to use the original file
                temp_path = webm_path
        
            # Load audio file for speech recognition
            with sr.AudioFile(temp_path) as source:
                # Adjust for ambient noise with shorter duration for real-time
                recognizer.adjust_for_ambient_noise(source, duration=0.2)
                # Record the entire audio
                audio = recognizer.record(source)
            
            # Convert speech to text
            text = recognize_speech(audio, language)
            
            # Clean up temporary file
            if os.path.exists(temp_path):
                os.remove(temp_path)
            
            return jsonify({
                'success': True,
                'text': text,
                'language': language,
                'debug': f"Processed audio file: {len(audio.frame_data)} bytes"
            })
            
        except Exception as e:
            # Clean up temporary files in case of error
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)
            raise e
            
    except sr.UnknownValueError:
        logger.info("Speech was not clear enough to recognize")
        return jsonify({'success': True, 'text': '', 'language': language, 'message': 'Speech not clear enough'})
    except sr.RequestError as e:
        logger.error(f"Speech recognition service error: {e}")
        return jsonify({'error': f'Speech recognition service error: {str(e)}'}, ), 500
    except Exception as e:
        logger.error(f"Unexpected error in live speech recognition: {e}")
        return jsonify({'error': f'Processing error: {str(e)}'}), 500

def recognize_speech(audio, language):
    """Recognize speech from audio data with multiple fallback options"""
    try:
        # First attempt: Use Google Speech Recognition
        text = recognizer.recognize_google(audio, language=language)
        logger.info(f"Google recognition successful: {text[:50]}...")
        return text
    except sr.UnknownValueError as e:
        logger.warning("Google Speech Recognition could not understand audio")
        # Try alternative recognition methods with different settings
        try:
            # Try with different language mapping
            alt_languages = {
                'ar-SA': ['ar', 'ar-EG', 'ar-AE'],
                'ar-EG': ['ar', 'ar-SA'], 
                'ar': ['ar-SA', 'ar-EG'],
                'en-US': ['en', 'en-GB'],
                'en-GB': ['en', 'en-US'],
                'en': ['en-US', 'en-GB']
            }
            
            fallback_langs = alt_languages.get(language, [language])
            
            for alt_lang in fallback_langs:
                try:
                    text = recognizer.recognize_google(audio, language=alt_lang)
                    logger.info(f"Recognition successful with {alt_lang}: {text[:50]}...")
                    return text
                except:
                    continue
                    
            # If all Google attempts fail, try other recognition engines
            try:
                # Try Sphinx (offline) if available
                text = recognizer.recognize_sphinx(audio)
                logger.info(f"Sphinx recognition successful: {text[:50]}...")
                return text
            except:
                pass
                
        except Exception as fallback_error:
            logger.error(f"All fallback recognition methods failed: {fallback_error}")
            
        raise sr.UnknownValueError("Could not understand the audio with any recognition method")
        
    except sr.RequestError as e:
        logger.error(f"Google Speech Recognition service error: {e}")
        # Try offline recognition as backup
        try:
            text = recognizer.recognize_sphinx(audio)
            logger.info(f"Fallback to Sphinx successful: {text[:50]}...")
            return text
        except:
            raise sr.RequestError(f"All speech recognition services failed: {e}")

@app.route('/api/supported-languages')
def supported_languages():
    """Get list of supported languages"""
    languages = {
        'en-US': 'English (US)',
        'en-GB': 'English (UK)',
        'ar-SA': 'Arabic (Saudi Arabia)',
        'ar-EG': 'Arabic (Egypt)',
        'ar': 'Arabic',
        'es-ES': 'Spanish (Spain)',
        'fr-FR': 'French (France)',
        'de-DE': 'German (Germany)',
        'it-IT': 'Italian (Italy)',
        'pt-BR': 'Portuguese (Brazil)',
        'ru-RU': 'Russian (Russia)',
        'ja-JP': 'Japanese (Japan)',
        'ko-KR': 'Korean (South Korea)',
        'zh-CN': 'Chinese (Simplified)',
        'hi-IN': 'Hindi (India)'
    }
    return jsonify(languages)

@app.errorhandler(413)
def too_large(e):
    """Handle file too large error"""
    return jsonify({'error': 'File too large. Maximum size is 16MB.'}), 413

@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    return jsonify({'error': 'Endpoint not found'}), 404

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
