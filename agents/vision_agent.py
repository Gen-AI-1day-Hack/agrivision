import google.generativeai as genai
import os
import json
from dotenv import load_dotenv

load_dotenv()



class VisionAgent:
    """Agent responsible for analyzing plant images and detecting diseases"""
    
    SYSTEM_PROMPT = """
You are an AI agriculture pathology expert specializing in plant disease detection.
Analyze the uploaded plant/crop image and identify any diseases or health issues.

Return your analysis in STRICT JSON format with NO markdown, explanations, or additional text.

JSON Structure:
{
  "disease_name": "string (or 'Healthy' if no disease)",
  "affected_crop": "string (crop type detected)",
  "symptoms_observed": "string (visible symptoms)",
  "severity": "string (None/Mild/Moderate/Severe/Critical)",
  "confidence": number (0-100),
  "is_healthy": boolean,
  "affected_parts": "string (leaves/stems/fruits/roots)",
  "visual_indicators": "string (spots, discoloration, wilting, etc.)"
}

Rules:
- confidence must be a number between 0 and 100
- is_healthy must be true or false (boolean)
- If plant is healthy: disease_name = "Healthy", severity = "None"
- Be precise and scientifically accurate
- Do NOT include any text outside the JSON object
"""
    
    def __init__(self):
        api_key = os.environ.get('GOOGLE_API_KEY')
        if not api_key:
            raise ValueError("GOOGLE_API_KEY environment variable not set")
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel("gemini-2.0-flash")
    
    def analyze_image(self, image_path):
        """
        Analyze a plant image for disease detection
        
        Args:
            image_path: Path to the image file
            
        Returns:
            dict: Analysis results with disease information
        """
        try:
            response = None  # Initialize to avoid scoping issues
            # Read image
            with open(image_path, 'rb') as f:
                img_bytes = f.read()
            
            # Determine mime type
            mime_type = self._get_mime_type(image_path)
            
            # Generate content
            response = self.model.generate_content([
                self.SYSTEM_PROMPT,
                {
                    "mime_type": mime_type,
                    "data": img_bytes
                }
            ])
            
            # Parse response
            result_text = response.text.strip()
            
            # Remove markdown code blocks if present
            if result_text.startswith('```json'):
                result_text = result_text[7:]
            if result_text.startswith('```'):
                result_text = result_text[3:]
            if result_text.endswith('```'):
                result_text = result_text[:-3]
            
            result_text = result_text.strip()
            
            # Parse JSON
            analysis = json.loads(result_text)
            
            return {
                'status': 'success',
                'vision': analysis
            }
            
        except json.JSONDecodeError as e:
            return {
                'status': 'error',
                'error': f'Failed to parse AI response: {str(e)}',
                'raw_response': response.text if response else 'No response'
            }
        except Exception as e:
            return {
                'status': 'error',
                'error': f'Vision analysis failed: {str(e)}'
            }
    
    def _get_mime_type(self, filepath):
        """Determine MIME type from file extension"""
        ext = filepath.lower().split('.')[-1]
        mime_types = {
            'jpg': 'image/jpeg',
            'jpeg': 'image/jpeg',
            'png': 'image/png',
            'webp': 'image/webp',
            'gif': 'image/gif'
        }
        return mime_types.get(ext, 'image/jpeg')
