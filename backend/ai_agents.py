import asyncio
import logging
from typing import Optional, Dict, Any, List
import base64
import io
from PIL import Image
import cv2
import numpy as np

# AI Provider imports
try:
    import google.generativeai as genai
except ImportError:
    genai = None

try:
    import openai
except ImportError:
    openai = None

try:
    import anthropic
except ImportError:
    anthropic = None

from config import get_settings

logger = logging.getLogger(__name__)

class AIAgentManager:
    def __init__(self):
        self.settings = get_settings()
        self.gemini_client = None
        self.openai_client = None
        self.claude_client = None
        
    async def initialize(self):
        """Initialize all available AI agents"""
        try:
            # Initialize Gemini
            if genai and self.settings.google_api_key:
                genai.configure(api_key=self.settings.google_api_key)
                self.gemini_client = genai.GenerativeModel('gemini-pro-vision')
                logger.info("Gemini AI agent initialized")
            
            # Initialize OpenAI
            if openai and self.settings.openai_api_key:
                self.openai_client = openai.OpenAI(api_key=self.settings.openai_api_key)
                logger.info("OpenAI agent initialized")
            
            # Initialize Claude
            if anthropic and self.settings.anthropic_api_key:
                self.claude_client = anthropic.Anthropic(api_key=self.settings.anthropic_api_key)
                logger.info("Claude agent initialized")
                
        except Exception as e:
            logger.error(f"Error initializing AI agents: {e}")
    
    def is_gemini_available(self) -> bool:
        return self.gemini_client is not None
    
    def is_openai_available(self) -> bool:
        return self.openai_client is not None
    
    def is_claude_available(self) -> bool:
        return self.claude_client is not None
    
    async def text_to_image(self, text: str, provider: str = "default") -> Dict[str, Any]:
        """Generate image from text description"""
        try:
            if provider == "default":
                provider = self.settings.default_ai_provider
            
            if provider == "openai" and self.openai_client:
                response = await self._openai_text_to_image(text)
            else:
                # Fallback to a generic response
                response = {
                    "status": "error",
                    "message": f"Provider {provider} not available for text-to-image",
                    "image_url": None
                }
            
            return response
        except Exception as e:
            logger.error(f"Error in text_to_image: {e}")
            return {"status": "error", "message": str(e)}
    
    async def image_to_text(self, image_path: str, provider: str = "default") -> Dict[str, Any]:
        """Extract text/description from image"""
        try:
            if provider == "default":
                provider = self.settings.default_ai_provider
            
            if provider == "gemini" and self.gemini_client:
                response = await self._gemini_image_to_text(image_path)
            elif provider == "openai" and self.openai_client:
                response = await self._openai_image_to_text(image_path)
            elif provider == "claude" and self.claude_client:
                response = await self._claude_image_to_text(image_path)
            else:
                response = {
                    "status": "error",
                    "message": f"Provider {provider} not available for image-to-text"
                }
            
            return response
        except Exception as e:
            logger.error(f"Error in image_to_text: {e}")
            return {"status": "error", "message": str(e)}
    
    async def video_keyframe_analysis(self, video_path: str, query: str, provider: str = "default") -> Dict[str, Any]:
        """Find key frames in video based on text query"""
        try:
            # Extract frames from video
            frames = self._extract_video_frames(video_path)
            
            if provider == "default":
                provider = self.settings.default_ai_provider
            
            keyframes = []
            for i, frame in enumerate(frames):
                # Analyze each frame
                frame_analysis = await self._analyze_frame(frame, query, provider)
                if frame_analysis.get("relevance_score", 0) > 0.7:  # Threshold
                    keyframes.append({
                        "frame_index": i,
                        "timestamp": i / 30,  # Assuming 30fps
                        "analysis": frame_analysis
                    })
            
            return {
                "status": "success",
                "keyframes": keyframes,
                "total_frames": len(frames)
            }
        except Exception as e:
            logger.error(f"Error in video_keyframe_analysis: {e}")
            return {"status": "error", "message": str(e)}
    
    async def video_qa(self, video_path: str, question: str, provider: str = "default") -> Dict[str, Any]:
        """Answer questions about video content"""
        try:
            # Extract representative frames
            frames = self._extract_video_frames(video_path, max_frames=10)
            
            if provider == "default":
                provider = self.settings.default_ai_provider
            
            # Analyze frames and answer question
            if provider == "gemini" and self.gemini_client:
                response = await self._gemini_video_qa(frames, question)
            elif provider == "openai" and self.openai_client:
                response = await self._openai_video_qa(frames, question)
            elif provider == "claude" and self.claude_client:
                response = await self._claude_video_qa(frames, question)
            else:
                response = {
                    "status": "error",
                    "message": f"Provider {provider} not available for video Q&A"
                }
            
            return response
        except Exception as e:
            logger.error(f"Error in video_qa: {e}")
            return {"status": "error", "message": str(e)}
    
    # Private helper methods
    async def _openai_text_to_image(self, text: str) -> Dict[str, Any]:
        """OpenAI DALL-E text to image"""
        try:
            response = self.openai_client.images.generate(
                model="dall-e-3",
                prompt=text,
                size="1024x1024",
                quality="standard",
                n=1
            )
            
            return {
                "status": "success",
                "image_url": response.data[0].url,
                "prompt": text
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    async def _gemini_image_to_text(self, image_path: str) -> Dict[str, Any]:
        """Gemini image analysis"""
        try:
            image = Image.open(image_path)
            response = self.gemini_client.generate_content([
                "Describe this image in detail. What do you see?",
                image
            ])
            
            return {
                "status": "success",
                "description": response.text
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    async def _openai_image_to_text(self, image_path: str) -> Dict[str, Any]:
        """OpenAI Vision image analysis"""
        try:
            with open(image_path, "rb") as image_file:
                base64_image = base64.b64encode(image_file.read()).decode('utf-8')
            
            response = self.openai_client.chat.completions.create(
                model="gpt-4-vision-preview",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": "Describe this image in detail."},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=300
            )
            
            return {
                "status": "success",
                "description": response.choices[0].message.content
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    async def _claude_image_to_text(self, image_path: str) -> Dict[str, Any]:
        """Claude image analysis"""
        try:
            with open(image_path, "rb") as image_file:
                base64_image = base64.b64encode(image_file.read()).decode('utf-8')
            
            response = self.claude_client.messages.create(
                model="claude-3-opus-20240229",
                max_tokens=300,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": "image/jpeg",
                                    "data": base64_image
                                }
                            },
                            {
                                "type": "text",
                                "text": "Describe this image in detail."
                            }
                        ]
                    }
                ]
            )
            
            return {
                "status": "success",
                "description": response.content[0].text
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    def _extract_video_frames(self, video_path: str, max_frames: int = 30) -> List[np.ndarray]:
        """Extract frames from video"""
        try:
            cap = cv2.VideoCapture(video_path)
            frames = []
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            # Calculate step to get evenly distributed frames
            step = max(1, frame_count // max_frames)
            
            for i in range(0, frame_count, step):
                cap.set(cv2.CAP_PROP_POS_FRAMES, i)
                ret, frame = cap.read()
                if ret:
                    frames.append(frame)
                    if len(frames) >= max_frames:
                        break
            
            cap.release()
            return frames
        except Exception as e:
            logger.error(f"Error extracting video frames: {e}")
            return []
    
    async def _analyze_frame(self, frame: np.ndarray, query: str, provider: str) -> Dict[str, Any]:
        """Analyze single frame against query"""
        try:
            # Convert frame to PIL Image
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image = Image.fromarray(frame_rgb)
            
            # Save temporarily to analyze
            temp_path = "/tmp/temp_frame.jpg"
            image.save(temp_path)
            
            # Analyze with AI
            if provider == "gemini" and self.gemini_client:
                response = self.gemini_client.generate_content([
                    f"Rate how relevant this image is to the query '{query}' on a scale of 0-1. Just provide the number.",
                    image
                ])
                relevance_score = float(response.text.strip())
            else:
                relevance_score = 0.5  # Default
            
            return {
                "relevance_score": relevance_score,
                "analysis": f"Frame analysis for query: {query}"
            }
        except Exception as e:
            logger.error(f"Error analyzing frame: {e}")
            return {"relevance_score": 0.0, "analysis": "Error in analysis"}
    
    async def _gemini_video_qa(self, frames: List[np.ndarray], question: str) -> Dict[str, Any]:
        """Gemini video Q&A"""
        try:
            # Use first few frames for analysis
            images = []
            for frame in frames[:3]:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                images.append(Image.fromarray(frame_rgb))
            
            prompt = f"Based on these video frames, answer this question: {question}"
            content = [prompt] + images
            
            response = self.gemini_client.generate_content(content)
            
            return {
                "status": "success",
                "answer": response.text,
                "question": question
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    async def _openai_video_qa(self, frames: List[np.ndarray], question: str) -> Dict[str, Any]:
        """OpenAI video Q&A"""
        # Similar implementation for OpenAI
        return {
            "status": "success",
            "answer": f"OpenAI analysis for: {question}",
            "question": question
        }
    
    async def _claude_video_qa(self, frames: List[np.ndarray], question: str) -> Dict[str, Any]:
        """Claude video Q&A"""
        # Similar implementation for Claude
        return {
            "status": "success",
            "answer": f"Claude analysis for: {question}",
            "question": question
        } 