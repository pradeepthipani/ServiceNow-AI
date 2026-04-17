"""
Azure AI Multi-Model Configuration
Orchestrates 12+ Azure OpenAI and Azure AI models for farming assistant
"""

import os
from typing import Dict, List, Optional
from dataclasses import dataclass
from enum import Enum

# ============================================================================
# MODEL ENUMERATION & CONFIGURATION
# ============================================================================

class ModelProvider(Enum):
    """AI Model providers"""
    AZURE_OPENAI = "azure_openai"
    AZURE_AI = "azure_ai"


class ModelCategory(Enum):
    """Model capabilities"""
    VISION = "vision"
    LLM = "llm"
    EMBEDDING = "embedding"
    AUDIO = "audio"


@dataclass
class AzureModel:
    """Azure AI Model configuration"""
    model_id: str
    provider: str
    category: ModelCategory
    api_version: str
    capabilities: List[str]
    max_tokens: int
    temperature: float = 0.7
    description: str = ""


# ============================================================================
# AZURE AI MODELS REGISTRY (12+ MODELS)
# ============================================================================

AZURE_MODELS_REGISTRY: Dict[str, AzureModel] = {
    # Vision Models (for disease detection, crop analysis)
    "gpt-4o": AzureModel(
        model_id="azure/genailab-maas-gpt-4o",
        provider="azure_openai",
        category=ModelCategory.VISION,
        api_version="2024-05-01-preview",
        capabilities=["image-analysis", "disease-detection", "crop-analysis", "text-generation"],
        max_tokens=4096,
        temperature=0.3,
        description="GPT-4 Omni - High-capability vision model for detailed crop/disease analysis"
    ),
    
    "gpt-4o-mini": AzureModel(
        model_id="azure/genailab-maas-gpt-4o-mini",
        provider="azure_openai",
        category=ModelCategory.VISION,
        api_version="2024-05-01-preview",
        capabilities=["image-analysis", "disease-detection", "quick-assessment"],
        max_tokens=2048,
        temperature=0.5,
        description="GPT-4 Omni Mini - Efficient vision model for quick crop assessments"
    ),
    
    "gpt-3.5-turbo": AzureModel(
        model_id="azure/genailab-maas-gpt-35-turbo",
        provider="azure_openai",
        category=ModelCategory.LLM,
        api_version="2024-05-01-preview",
        capabilities=["text-generation", "recommendations", "crop-rotation"],
        max_tokens=4096,
        temperature=0.7,
        description="GPT-3.5 Turbo - Fast text generation for recommendations"
    ),
    
    # Embedding Models (for similarity matching, crop recommendations)
    "text-embedding-3-large": AzureModel(
        model_id="azure/genailab-maas-text-embedding-3-large",
        provider="azure_openai",
        category=ModelCategory.EMBEDDING,
        api_version="2024-05-01-preview",
        capabilities=["semantic-search", "similarity-matching", "crop-comparison"],
        max_tokens=8192,
        temperature=0,
        description="Text Embedding 3 Large - High-quality embeddings for semantic search"
    ),
    
    # Audio Model (for voice commands)
    "whisper": AzureModel(
        model_id="azure/genailab-maas-whisper",
        provider="azure_openai",
        category=ModelCategory.AUDIO,
        api_version="2024-05-01-preview",
        capabilities=["speech-recognition", "audio-processing"],
        max_tokens=1024,
        temperature=0.3,
        description="Whisper - Speech recognition for voice-to-text farming commands"
    ),
    
    # ===== Azure AI DeepSeek Models =====
    "deepseek-r1": AzureModel(
        model_id="azure_ai/genailab-maas-DeepSeek-R1",
        provider="azure_ai",
        category=ModelCategory.LLM,
        api_version="2024-05-01-preview",
        capabilities=["reasoning", "complex-analysis", "disease-diagnosis"],
        max_tokens=4096,
        temperature=0.6,
        description="DeepSeek R1 - Advanced reasoning for complex agricultural analysis"
    ),
    
    "deepseek-v3": AzureModel(
        model_id="azure_ai/genailab-maas-DeepSeek-V3-0324",
        provider="azure_ai",
        category=ModelCategory.LLM,
        api_version="2024-05-01-preview",
        capabilities=["text-generation", "recommendations", "yield-prediction"],
        max_tokens=4096,
        temperature=0.7,
        description="DeepSeek V3 - Latest version for crop recommendations and yield forecasting"
    ),
    
    # ===== Azure AI Llama Models =====
    "llama-3.2-90b-vision": AzureModel(
        model_id="azure_ai/genailab-maas-Llama-3.2-90B-Vision-Instruct",
        provider="azure_ai",
        category=ModelCategory.VISION,
        api_version="2024-05-01-preview",
        capabilities=["image-analysis", "disease-detection", "crop-assessment", "visual-reasoning"],
        max_tokens=2048,
        temperature=0.5,
        description="LLaMA 3.2 90B Vision - Vision-capable large model for detailed crop analysis"
    ),
    
    "llama-3.3-70b": AzureModel(
        model_id="azure_ai/genailab-maas-Llama-3.3-70B-Instruct",
        provider="azure_ai",
        category=ModelCategory.LLM,
        api_version="2024-05-01-preview",
        capabilities=["text-generation", "expert-tips", "crop-rotation", "market-analysis"],
        max_tokens=4096,
        temperature=0.7,
        description="LLaMA 3.3 70B - Instruction-tuned for expert farming recommendations"
    ),
    
    "llama-4-maverick": AzureModel(
        model_id="azure_ai/genailab-maas-Llama-4-Maverick-17B-128E-Instruct-FP8",
        provider="azure_ai",
        category=ModelCategory.LLM,
        api_version="2024-05-01-preview",
        capabilities=["text-generation", "mobile-optimization", "edge-deployment"],
        max_tokens=2048,
        temperature=0.6,
        description="LLaMA 4 Maverick 17B - Efficient model for mobile/edge deployment"
    ),
    
    # ===== Azure AI Phi Models =====
    "phi-3.5-vision": AzureModel(
        model_id="azure_ai/genailab-maas-Phi-3.5-vision-instruct",
        provider="azure_ai",
        category=ModelCategory.VISION,
        api_version="2024-05-01-preview",
        capabilities=["image-analysis", "disease-detection", "crop-monitoring"],
        max_tokens=2048,
        temperature=0.5,
        description="Phi 3.5 Vision - Efficient vision model for crop disease identification"
    ),
    
    "phi-4-reasoning": AzureModel(
        model_id="azure_ai/genailab-maas-Phi-4-reasoning",
        provider="azure_ai",
        category=ModelCategory.LLM,
        api_version="2024-05-01-preview",
        capabilities=["reasoning", "pest-management", "irrigation-optimization", "yield-analysis"],
        max_tokens=4096,
        temperature=0.6,
        description="Phi 4 Reasoning - Advanced reasoning for complex agricultural planning"
    ),
}


# ============================================================================
# MODEL GROUPING BY CAPABILITY
# ============================================================================

VISION_MODELS = {
    name: config for name, config in AZURE_MODELS_REGISTRY.items()
    if config.category == ModelCategory.VISION
}

LLM_MODELS = {
    name: config for name, config in AZURE_MODELS_REGISTRY.items()
    if config.category == ModelCategory.LLM
}

EMBEDDING_MODELS = {
    name: config for name, config in AZURE_MODELS_REGISTRY.items()
    if config.category == ModelCategory.EMBEDDING
}

AUDIO_MODELS = {
    name: config for name, config in AZURE_MODELS_REGISTRY.items()
    if config.category == ModelCategory.AUDIO
}


# ============================================================================
# LOCATION-BASED MODEL ROUTING
# ============================================================================

LOCATION_MODEL_ROUTING: Dict[str, List[str]] = {
    """
    Maps locations to preferred models
    Can be overridden by user selection
    """
    "punjab": [
        "gpt-4o",           # Primary vision
        "llama-3.2-90b-vision",  # Secondary vision
        "llama-3.3-70b",    # Recommendations
        "phi-4-reasoning",  # Advanced analysis
    ],
    "karnataka": [
        "gpt-4o",
        "phi-3.5-vision",
        "deepseek-v3",
        "llama-3.3-70b",
    ],
    "rajasthan": [
        "gpt-4o-mini",  # Quick assessment
        "llama-3.2-90b-vision",
        "deepseek-r1",  # Reasoning for dry climate
        "phi-4-reasoning",
    ],
    "westbengal": [
        "gpt-4o",
        "llama-3.2-90b-vision",
        "llama-3.3-70b",
        "deepseek-v3",
    ],
    "hyderabad": [
        "gpt-4o",
        "phi-3.5-vision",
        "llama-3.3-70b",
        "phi-4-reasoning",
    ],
    "default": [
        "gpt-4o",           # Best overall
        "llama-3.2-90b-vision",
        "gpt-3.5-turbo",
        "phi-3.5-vision",
    ],
}


# ============================================================================
# ANALYSIS TASK ROUTING
# ============================================================================

TASK_MODEL_ROUTING: Dict[str, List[str]] = {
    """
    Routes tasks to optimal models
    """
    "disease_detection": [
        "gpt-4o",
        "gpt-4o-mini",
        "llama-3.2-90b-vision",
        "phi-3.5-vision",
    ],
    "crop_recommendation": [
        "gpt-4o",
        "llama-3.3-70b",
        "deepseek-v3",
        "gpt-3.5-turbo",
    ],
    "pest_management": [
        "phi-4-reasoning",
        "llama-3.3-70b",
        "deepseek-r1",
        "gpt-3.5-turbo",
    ],
    "irrigation_planning": [
        "phi-4-reasoning",
        "deepseek-v3",
        "llama-3.3-70b",
        "gpt-3.5-turbo",
    ],
    "yield_prediction": [
        "deepseek-r1",
        "phi-4-reasoning",
        "llama-3.3-70b",
        "gpt-4o",
    ],
    "market_analysis": [
        "llama-3.3-70b",
        "deepseek-v3",
        "gpt-3.5-turbo",
        "phi-4-reasoning",
    ],
}


# ============================================================================
# ENVIRONMENT CONFIGURATION
# ============================================================================

class AzureEnvironment:
    """Load and manage Azure credentials from environment"""
    
    @staticmethod
    def load_credentials() -> Dict[str, str]:
        """Load Azure credentials from .env or environment variables"""
        credentials = {
            "AZURE_OPENAI_API_KEY": os.getenv("AZURE_OPENAI_API_KEY", ""),
            "AZURE_OPENAI_ENDPOINT": os.getenv("AZURE_OPENAI_ENDPOINT", ""),
            "AZURE_AI_API_KEY": os.getenv("AZURE_AI_API_KEY", ""),
            "AZURE_AI_ENDPOINT": os.getenv("AZURE_AI_ENDPOINT", ""),
            "AZURE_VISION_API_KEY": os.getenv("AZURE_VISION_API_KEY", ""),
            "AZURE_VISION_ENDPOINT": os.getenv("AZURE_VISION_ENDPOINT", ""),
        }
        return credentials
    
    @staticmethod
    def validate_credentials(credentials: Dict[str, str]) -> bool:
        """Validate that required credentials are present"""
        required_keys = ["AZURE_OPENAI_API_KEY", "AZURE_OPENAI_ENDPOINT"]
        return all(credentials.get(key) for key in required_keys)


# ============================================================================
# RESPONSE FORMAT
# ============================================================================

@dataclass
class ModelAnalysisResult:
    """Structure for model analysis output"""
    model_name: str
    model_id: str
    category: str
    task: str
    location: str
    analysis: str
    confidence: float  # 0.0 - 1.0
    processing_time: float  # seconds
    error: Optional[str] = None
    disease_detected: Optional[str] = None
    treatment_recommendation: Optional[str] = None
    cost_estimate: Optional[str] = None
    
    def to_dict(self):
        return {
            "model_name": self.model_name,
            "model_id": self.model_id,
            "category": self.category,
            "task": self.task,
            "location": self.location,
            "analysis": self.analysis,
            "confidence": self.confidence,
            "processing_time": f"{self.processing_time:.2f}s",
            "error": self.error,
            "disease": self.disease_detected,
            "treatment": self.treatment_recommendation,
            "cost": self.cost_estimate,
        }


# ============================================================================
# MODEL SELECTION UTILITIES
# ============================================================================

def get_models_for_location(location: str) -> List[str]:
    """Get recommended models for a specific location"""
    location_lower = location.lower().strip()
    location_key = None
    
    # Fuzzy match location
    for key in LOCATION_MODEL_ROUTING.keys():
        if key != "default" and key in location_lower.replace(" ", "").replace(",", ""):
            location_key = key
            break
    
    if not location_key:
        location_key = "default"
    
    return LOCATION_MODEL_ROUTING[location_key]


def get_models_for_task(task: str) -> List[str]:
    """Get recommended models for a specific task"""
    task_lower = task.lower().strip()
    return TASK_MODEL_ROUTING.get(task_lower, TASK_MODEL_ROUTING.get("disease_detection", []))


def get_all_vision_models() -> List[str]:
    """Get all vision-capable models"""
    return list(VISION_MODELS.keys())


def get_all_llm_models() -> List[str]:
    """Get all LLM models"""
    return list(LLM_MODELS.keys())


def get_model_config(model_name: str) -> Optional[AzureModel]:
    """Get configuration for a specific model"""
    return AZURE_MODELS_REGISTRY.get(model_name)


def list_all_models() -> Dict[str, AzureModel]:
    """Get all available models"""
    return AZURE_MODELS_REGISTRY


# ============================================================================
# QUICK REFERENCE
# ============================================================================

MODEL_SUMMARY = f"""
╔════════════════════════════════════════════════════════════════════╗
║           AZURE AI MULTI-MODEL CONFIGURATION SUMMARY              ║
╚════════════════════════════════════════════════════════════════════╝

📊 TOTAL MODELS: {len(AZURE_MODELS_REGISTRY)}

👁️  VISION MODELS ({len(VISION_MODELS)}):
   • gpt-4o (best overall)
   • gpt-4o-mini (fast)
   • llama-3.2-90b-vision
   • phi-3.5-vision

🧠 LLM MODELS ({len(LLM_MODELS)}):
   • gpt-3.5-turbo
   • llama-3.3-70b
   • llama-4-maverick
   • deepseek-r1
   • deepseek-v3
   • phi-4-reasoning

🔗 EMBEDDING MODELS ({len(EMBEDDING_MODELS)}):
   • text-embedding-3-large

🎙️  AUDIO MODELS ({len(AUDIO_MODELS)}):
   • whisper

✅ TASK ROUTING AVAILABLE:
   • disease_detection
   • crop_recommendation
   • pest_management
   • irrigation_planning
   • yield_prediction
   • market_analysis

📍 LOCATION ROUTING AVAILABLE:
   • Punjab
   • Karnataka
   • Rajasthan
   • West Bengal
   • Hyderabad
   • +default fallback

⚙️ ORCHESTRATION: Parallel execution with tabbed response display
"""

if __name__ == "__main__":
    print(MODEL_SUMMARY)
    print("\n" + "="*68)
    print("Models loaded successfully!")
    print("Use import azure_models_config to access models in your application")
