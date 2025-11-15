from .vision_agent import VisionAgent
from .agronomy_agent import AgronomyAgent
import json
from datetime import datetime

class AgriOrchestrator:
    """
    Main orchestrator that coordinates all agents to process plant disease detection requests
    """
    
    def __init__(self):
        """Initialize all agents"""
        self.vision_agent = VisionAgent()
        self.agronomy_agent = AgronomyAgent()
    
    def process_image(self, image_path, metadata):
        """
        Process an image through the multi-agent pipeline
        
        Args:
            image_path: Path to the uploaded image
            metadata: Dictionary containing job_id, crop_type, location, etc.
            
        Returns:
            dict: Complete analysis results with vision and recommendations
        """
        result = {
            'job_id': metadata.get('job_id'),
            'timestamp': datetime.now().isoformat(),
            'metadata': metadata,
            'status': 'processing'
        }
        
        try:
            # Step 1: Vision Analysis
            print(f"[AgriOrchestrator] Step 1: Vision analysis for {metadata.get('filename')}")
            vision_result = self.vision_agent.analyze_image(image_path)
            
            if vision_result['status'] != 'success':
                result['status'] = 'error'
                result['error'] = vision_result.get('error', 'Vision analysis failed')
                return result
            
            result['vision'] = vision_result['vision']
            
            # Step 2: Agronomy Recommendations
            print(f"[AgriOrchestrator] Step 2: Generating recommendations")
            agronomy_result = self.agronomy_agent.generate_recommendations(
                vision_result['vision'], 
                metadata
            )
            
            if agronomy_result['status'] != 'success':
                result['status'] = 'partial'
                result['warning'] = agronomy_result.get('error', 'Recommendations failed')
                # Continue even if recommendations fail
            else:
                result['advice'] = agronomy_result['advice']
            
            # Final status
            result['status'] = 'success'
            
            # Save result to file (simple storage)
            self._save_result(result)
            
            print(f"[AgriOrchestrator] Processing complete for job {result['job_id']}")
            
            return result
            
        except Exception as e:
            result['status'] = 'error'
            result['error'] = f'Orchestration failed: {str(e)}'
            return result
    
    def _save_result(self, result):
        """Save result to a JSON file for history"""
        try:
            import os
            history_dir = 'history'
            os.makedirs(history_dir, exist_ok=True)
            
            filename = f"{history_dir}/{result['job_id']}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[AgriOrchestrator] Warning: Could not save result: {str(e)}")
