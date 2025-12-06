"""
Flask Application for Vijay Industries Website
Serves static files and provides API endpoints for contact forms
"""

from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import json
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__, 
            static_folder='code',
            static_url_path='',
            template_folder='code')

# Enable CORS for API endpoints
CORS(app)

# Configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Data storage directory (for development - use database in production)
DATA_DIR = 'data'
CONTACTS_FILE = os.path.join(DATA_DIR, 'contacts.json')

# Ensure data directory exists
os.makedirs(DATA_DIR, exist_ok=True)

# Initialize contacts file if it doesn't exist
if not os.path.exists(CONTACTS_FILE):
    with open(CONTACTS_FILE, 'w') as f:
        json.dump([], f)


def load_contacts():
    """Load contacts from JSON file"""
    try:
        with open(CONTACTS_FILE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_contact(contact_data):
    """Save contact submission to JSON file"""
    contacts = load_contacts()
    contact_data['id'] = len(contacts) + 1
    contact_data['timestamp'] = datetime.now().isoformat()
    contacts.append(contact_data)
    
    with open(CONTACTS_FILE, 'w') as f:
        json.dump(contacts, f, indent=2)
    
    return contact_data


# Routes
@app.route('/')
def index():
    """Serve the main index.html file"""
    return send_from_directory('code', 'index.html')


@app.route('/<path:path>')
def serve_static(path):
    """Serve static files (CSS, JS, images, etc.)"""
    return send_from_directory('code', path)


# API Endpoints
@app.route('/api/contact', methods=['POST'])
def submit_contact():
    """
    Handle contact form submissions
    Expected JSON payload:
    {
        "name": "John Doe",
        "email": "john@example.com",
        "phone": "+91 1234567890",
        "subject": "Inquiry",
        "message": "Hello, I need information about transformers"
    }
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'email', 'message']
        missing_fields = [field for field in required_fields if not data.get(field)]
        
        if missing_fields:
            return jsonify({
                'success': False,
                'error': f'Missing required fields: {", ".join(missing_fields)}'
            }), 400
        
        # Validate email format (basic)
        email = data.get('email', '').strip()
        if '@' not in email or '.' not in email:
            return jsonify({
                'success': False,
                'error': 'Invalid email format'
            }), 400
        
        # Prepare contact data
        contact_data = {
            'name': data.get('name', '').strip(),
            'email': email,
            'phone': data.get('phone', '').strip(),
            'subject': data.get('subject', 'General Inquiry').strip(),
            'message': data.get('message', '').strip(),
            'service_type': data.get('service_type', '').strip()
        }
        
        # Save contact
        saved_contact = save_contact(contact_data)
        
        logger.info(f"New contact submission: {saved_contact['name']} ({saved_contact['email']})")
        
        # In production, you would:
        # 1. Send email notification
        # 2. Save to database
        # 3. Send auto-reply to user
        
        return jsonify({
            'success': True,
            'message': 'Thank you for contacting us! We will get back to you soon.',
            'contact_id': saved_contact['id']
        }), 200
        
    except Exception as e:
        logger.error(f"Error processing contact form: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'An error occurred while processing your request. Please try again later.'
        }), 500


@app.route('/api/quote', methods=['POST'])
def submit_quote():
    """
    Handle quote request submissions
    Expected JSON payload:
    {
        "name": "John Doe",
        "email": "john@example.com",
        "phone": "+91 1234567890",
        "transformer_type": "Distribution Transformer",
        "specifications": "100 kVA, 11kV/415V",
        "quantity": "5",
        "message": "Additional requirements"
    }
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'email', 'phone']
        missing_fields = [field for field in required_fields if not data.get(field)]
        
        if missing_fields:
            return jsonify({
                'success': False,
                'error': f'Missing required fields: {", ".join(missing_fields)}'
            }), 400
        
        # Prepare quote data
        quote_data = {
            'name': data.get('name', '').strip(),
            'email': data.get('email', '').strip(),
            'phone': data.get('phone', '').strip(),
            'transformer_type': data.get('transformer_type', '').strip(),
            'specifications': data.get('specifications', '').strip(),
            'quantity': data.get('quantity', '').strip(),
            'message': data.get('message', '').strip(),
            'type': 'quote_request'
        }
        
        # Save quote request
        saved_quote = save_contact(quote_data)
        
        logger.info(f"New quote request: {saved_quote['name']} - {saved_quote['transformer_type']}")
        
        return jsonify({
            'success': True,
            'message': 'Thank you for your quote request! We will send you pricing details soon.',
            'quote_id': saved_quote['id']
        }), 200
        
    except Exception as e:
        logger.error(f"Error processing quote request: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'An error occurred while processing your request. Please try again later.'
        }), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint for monitoring"""
    return jsonify({
        'status': 'healthy',
        'service': 'Vijay Industries API',
        'timestamp': datetime.now().isoformat()
    }), 200


@app.route('/api/contacts', methods=['GET'])
def get_contacts():
    """
    Get all contact submissions (for admin use)
    In production, add authentication/authorization
    """
    try:
        # In production, add authentication here
        # if not is_authenticated():
        #     return jsonify({'error': 'Unauthorized'}), 401
        
        contacts = load_contacts()
        return jsonify({
            'success': True,
            'count': len(contacts),
            'contacts': contacts
        }), 200
    except Exception as e:
        logger.error(f"Error loading contacts: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Failed to load contacts'
        }), 500


# Error handlers
@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return send_from_directory('code', 'index.html'), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500


if __name__ == '__main__':
    # Development server
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'
    
    app.run(
        host='0.0.0.0',
        port=port,
        debug=debug
    )

