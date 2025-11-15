import google.generativeai as genai
import os
import json
from dotenv import load_dotenv

load_dotenv()

class AgronomyAgent:
    """Agent responsible for providing treatment recommendations and agricultural advice"""
    
    def __init__(self):
        api_key = os.environ.get('GOOGLE_API_KEY')
        if not api_key:
            raise ValueError("GOOGLE_API_KEY environment variable not set")
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel("gemini-2.0-flash")
    
    def generate_recommendations(self, vision_output, metadata):
        """
        Generate treatment recommendations based on vision analysis
        
        Args:
            vision_output: Results from VisionAgent
            metadata: Additional context (crop type, location, etc.)
            
        Returns:
            dict: Treatment recommendations and advice
        """
        try:
            response = None  # Initialize to avoid scoping issues
            # Build prompt with vision results and metadata
            prompt = f"""
You are an expert agricultural advisor. Based on the disease analysis below, provide detailed treatment recommendations.

DISEASE ANALYSIS:
{json.dumps(vision_output, indent=2)}

METADATA:
- Crop Type: {metadata.get('crop_type', 'Unknown')}

Provide recommendations in STRICT JSON format with NO markdown or extra text:

{{
  "disease_summary": "string (brief summary)",
  "immediate_actions": ["action1", "action2", "action3"],
  "treatment_steps": [
    {{"step": 1, "action": "string", "timing": "string"}},
    {{"step": 2, "action": "string", "timing": "string"}},
    {{"step": 3, "action": "string", "timing": "string"}}
  ],
  "recommended_products": [
    {{"name": "string", "type": "fungicide/pesticide/organic", "application": "string"}},
    {{"name": "string", "type": "fungicide/pesticide/organic", "application": "string"}}
  ],
  "preventive_measures": ["measure1", "measure2", "measure3"],
  "expected_recovery_time": "string (e.g., '7-14 days')",
  "monitoring_frequency": "string (e.g., 'Daily for first week')",
  "organic_alternatives": ["alternative1", "alternative2"],
  "cost_estimate": "string (approximate cost in INR)",
  "risk_level": "string (Low/Medium/High/Critical)"
}}

IMPORTANT:
- Be practical and specific for Indian farmers
- Include both chemical and organic options
- Consider cost-effectiveness
- Provide exact dosage and application methods
- Return ONLY valid JSON, no markdown or explanations
"""
            
            response = self.model.generate_content(prompt)
            result_text = response.text.strip()
            
            # Clean response
            if result_text.startswith('```json'):
                result_text = result_text[7:]
            if result_text.startswith('```'):
                result_text = result_text[3:]
            if result_text.endswith('```'):
                result_text = result_text[:-3]
            
            result_text = result_text.strip()
            
            # Parse JSON
            recommendations = json.loads(result_text)
            
            return {
                'status': 'success',
                'advice': recommendations
            }
            
        except json.JSONDecodeError as e:
            return {
                'status': 'error',
                'error': f'Failed to parse recommendations: {str(e)}',
                'raw_response': response.text if response else 'No response'
            }
        except Exception as e:
            return {
                'status': 'error',
                'error': f'Agronomy analysis failed: {str(e)}'
            }
