from flask import Flask, render_template, request, jsonify, session
import os
from werkzeug.utils import secure_filename
from datetime import datetime
import uuid
from agents.orchestrator import AgriOrchestrator
from agents.chat_agent import ChatAgent

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'webp'}

# Create uploads directory if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize orchestrator
orchestrator = AgriOrchestrator()
chat_agent = ChatAgent()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/')
def index():
    """Render the main page"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_image():
    """Handle image upload and disease detection"""
    try:
        # Check if file is present
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Please upload PNG, JPG, or JPEG'}), 400
        
        # Get optional metadata
        crop_type = request.form.get('crop_type', 'Unknown')
        
        # Save file with unique name
        job_id = str(uuid.uuid4())
        filename = secure_filename(f"{job_id}_{file.filename}")
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Prepare metadata
        metadata = {
            'job_id': job_id,
            'crop_type': crop_type,
            'uploaded_at': datetime.now().isoformat(),
            'filename': filename
        }
        
        # Process image through multi-agent orchestrator
        result = orchestrator.process_image(filepath, metadata)

        # Store latest analysis context in session for chat assistant
        try:
            session['last_analysis_context'] = {
                'job_id': result.get('job_id'),
                'metadata': result.get('metadata'),
                'vision': result.get('vision'),
                'advice': result.get('advice'),
            }
        except Exception:
            session['last_analysis_context'] = None
        
        # Add image path to result
        result['image_filename'] = filename
        
        return jsonify(result)
    
    except Exception as e:
        app.logger.error(f"Error processing image: {str(e)}")
        return jsonify({'error': f'Error processing image: {str(e)}'}), 500

@app.route('/history')
def history():
    """View diagnosis history"""
    return render_template('history.html')

@app.route('/about')
def about():
    """About page"""
    return render_template('about.html')


@app.route('/chat/message', methods=['POST'])
def chat_message():
    data = request.get_json(silent=True) or {}
    message = (data.get('message') or '').strip()
    if not message:
        return jsonify({'error': 'Message is required'}), 400

    context = data.get('context') or session.get('last_analysis_context')

    chat_session_id = session.get('chat_session_id')
    if not chat_session_id:
        chat_session_id = str(uuid.uuid4())
        session['chat_session_id'] = chat_session_id

    user_id = session.get('user_id')
    if not user_id:
        user_id = str(uuid.uuid4())
        session['user_id'] = user_id

    try:
        reply = chat_agent.send_message(
            user_id=user_id,
            session_id=chat_session_id,
            message=message,
            context=context,
        )
        return jsonify({'reply': reply, 'session_id': chat_session_id})
    except Exception as e:
        app.logger.error(f"Chat error: {str(e)}")
        return jsonify({'error': 'Chat failed. Please try again.'}), 500

@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': 'File too large. Maximum size is 16MB'}), 413

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
