# local_llm_service.py - UPDATED
import logging
from typing import Dict, Any
import re

from config import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LocalLLMService:
    """Enhanced Local LLM service for physics content creation"""
    
    def __init__(self):
        self.initialized = False
        self.physics_knowledge = self._load_physics_knowledge()
        
    def _load_physics_knowledge(self):
        """Load comprehensive physics knowledge base"""
        return {
            "newton": {
                "explanation": """**Newton's Laws of Motion**

1. **First Law (Law of Inertia):** 
   An object at rest stays at rest, and an object in motion stays in motion with the same speed and in the same direction unless acted upon by an unbalanced force.

2. **Second Law (F = ma):**
   The acceleration of an object is directly proportional to the net force acting on it and inversely proportional to its mass. Formula: **F = m × a**

3. **Third Law (Action-Reaction):**
   For every action, there is an equal and opposite reaction.""",
                "quiz": """**Quiz: Newton's Laws**

**Question:** What is Newton's First Law also known as?
**Options:**
A) Law of Acceleration
B) Law of Inertia
C) Law of Momentum
D) Law of Force

**Correct Answer:** B) Law of Inertia

**Explanation:** Newton's First Law describes how objects resist changes in motion, which is called inertia."""
            },
            "gravity": {
                "explanation": """**Gravity**

Gravity is a fundamental force that attracts objects with mass toward each other.

**Key Points:**
- On Earth, gravity gives objects weight
- Described by Newton's Law of Universal Gravitation: **F = G × (m₁ × m₂) / r²**
- Acceleration due to gravity on Earth: **g ≈ 9.8 m/s²**
- Causes planets to orbit stars""",
                "quiz": """**Quiz: Gravity**

**Question:** What is the approximate acceleration due to gravity on Earth?
**Options:**
A) 5.8 m/s²
B) 9.8 m/s²
C) 12.8 m/s²
D) 15.8 m/s²

**Correct Answer:** B) 9.8 m/s²

**Explanation:** The standard acceleration due to gravity on Earth's surface is approximately 9.8 meters per second squared."""
            },
            "electricity": {
                "explanation": """**Electricity**

Electricity is the flow of electric charge, usually electrons.

**Key Concepts:**
- **Current (I):** Flow of electric charge (measured in Amperes)
- **Voltage (V):** Electric potential difference (measured in Volts)
- **Resistance (R):** Opposition to current flow (measured in Ohms)
- **Ohm's Law:** **V = I × R**

**Types of Electricity:**
1. **Static Electricity:** Stationary charges
2. **Current Electricity:** Moving charges
3. **Direct Current (DC):** One-direction flow
4. **Alternating Current (AC):** Periodic reversal of direction""",
                "quiz": """**Quiz: Electricity**

**Question:** What is Ohm's Law formula?
**Options:**
A) V = I + R
B) I = V × R
C) V = I × R
D) R = V + I

**Correct Answer:** C) V = I × R

**Explanation:** Ohm's Law states that voltage equals current multiplied by resistance."""
            },
            "chemical": {
                "explanation": """**Chemical Reactions**

Chemical reactions involve the rearrangement of atoms to form new substances.

**Key Types:**
1. **Combination:** A + B → AB
2. **Decomposition:** AB → A + B
3. **Single Displacement:** A + BC → AC + B
4. **Double Displacement:** AB + CD → AD + CB
5. **Combustion:** Fuel + O₂ → CO₂ + H₂O

**Indicators of Chemical Reactions:**
- Color change
- Temperature change
- Gas production
- Precipitate formation""",
                "quiz": """**Quiz: Chemical Reactions**

**Question:** Which type of reaction is: 2H₂ + O₂ → 2H₂O?
**Options:**
A) Decomposition
B) Combination
C) Displacement
D) Combustion

**Correct Answer:** B) Combination

**Explanation:** This is a combination reaction where hydrogen and oxygen combine to form water."""
            },
            "light": {
                "explanation": """**Light and Reflection**

Light is electromagnetic radiation visible to the human eye.

**Key Properties:**
- **Reflection:** Bouncing of light off a surface
- **Refraction:** Bending of light passing through different media
- **Diffraction:** Spreading of light around obstacles
- **Dispersion:** Separation of light into colors (rainbow effect)

**Laws of Reflection:**
1. Incident ray, reflected ray, and normal all lie in the same plane
2. Angle of incidence = Angle of reflection""",
                "quiz": """**Quiz: Light**

**Question:** What happens during refraction of light?
**Options:**
A) Light bounces back
B) Light bends
C) Light splits into colors
D) Light is absorbed

**Correct Answer:** B) Light bends

**Explanation:** Refraction is the bending of light when it passes from one medium to another."""
            },
            "magnetic": {
                "explanation": """**Magnetic Effects**

Magnetism is a force that attracts or repels certain materials.

**Key Concepts:**
- **Magnetic Field:** Region around a magnet where magnetic force acts
- **Magnetic Poles:** North and South poles (like poles repel, unlike attract)
- **Electromagnetism:** Magnetic field created by electric current
- **Faraday's Law:** Changing magnetic field induces electric current

**Applications:**
- Electric motors
- Generators
- Transformers
- Magnetic resonance imaging (MRI)""",
                "quiz": """**Quiz: Magnetism**

**Question:** What happens when like magnetic poles are brought together?
**Options:**
A) They attract
B) They repel
C) They cancel each other
D) Nothing happens

**Correct Answer:** B) They repel

**Explanation:** Like magnetic poles (N-N or S-S) repel each other."""
            }
        }
        
    def initialize(self):
        """Initialize local service"""
        logger.info("🔄 Initializing Local Physics Tutor")
        self.initialized = True
        logger.info("✅ Local Physics Tutor ready")
    
    def generate_explanation(self, question: str, context: str) -> Dict[str, Any]:
        """Generate physics explanation based on question and PDF context"""
        question_lower = question.lower()
        
        # Check if we have specific knowledge for this topic
        for key, knowledge in self.physics_knowledge.items():
            if key in question_lower:
                return {
                    "explanation": knowledge["explanation"],
                    "question": question,
                    "context_used": f"Physics knowledge base: {key}",
                    "model": getattr(config, 'LOCAL_MODEL_NAME', 'local-physics-tutor'),  # FIXED: Use LOCAL_MODEL_NAME
                    "success": True
                }
        
        # Try to extract relevant information from PDF context
        if context and "No relevant physics content" not in context:
            # Create enhanced response using both knowledge base and PDF context
            enhanced_response = self._create_enhanced_response(question, context)
            return {
                "explanation": enhanced_response,
                "question": question,
                "context_used": context[:300] + "..." if len(context) > 300 else context,
                "model": getattr(config, 'LOCAL_MODEL_NAME', 'local-physics-tutor'),  # FIXED: Use LOCAL_MODEL_NAME
                "success": True
            }
        
        # Generic physics response
        return {
            "explanation": f"""**Physics Answer**

**Question:** {question}

Based on physics principles, this topic relates to fundamental concepts studied in physics. 

**Key Areas to Consider:**
- **Mechanics:** Motion, forces, energy, momentum
- **Thermodynamics:** Heat, temperature, energy transfer
- **Electromagnetism:** Electricity, magnetism, light
- **Modern Physics:** Quantum mechanics, relativity

**Suggested Approach:**
1. Review the basic principles related to this topic
2. Understand the mathematical relationships involved
3. Study real-world applications
4. Practice with related problems

*Note: For detailed explanations from your specific PDF content, try asking more specific questions.*""",
            "question": question,
            "context_used": "General physics principles",
            "model": getattr(config, 'LOCAL_MODEL_NAME', 'local-physics-tutor'),  # FIXED: Use LOCAL_MODEL_NAME
            "success": True
        }
    
    def _create_enhanced_response(self, question: str, context: str) -> str:
        """Create enhanced response using PDF context"""
        # Extract key sentences from context
        sentences = re.split(r'[.!?]+', context)
        relevant_sentences = [s.strip() for s in sentences if any(word in s.lower() for word in question.lower().split())]
        
        if relevant_sentences:
            key_points = "\n".join([f"• {s}" for s in relevant_sentences[:5]])
            
            return f"""**Answer Based on Your Physics Materials**

**Question:** {question}

**Key Information from Your PDFs:**
{key_points}

**Explanation:**
The materials in your physics PDFs cover this topic with the information shown above. This forms the basis for understanding {question.lower()}.

**To Deepen Your Understanding:**
1. Review the full context in your PDF materials
2. Connect these concepts to related topics
3. Practice applying these principles to problems
4. Discuss with peers or teachers for clarification"""
        else:
            return f"""**Physics Answer**

**Question:** {question}

Your physics materials contain relevant information on this topic. Based on the provided context:

{context[:500]}...

**Next Steps:**
1. Study the full section in your PDFs
2. Take notes on key concepts
3. Try to explain the topic in your own words
4. Apply the concepts to practice problems"""
    
    def generate_quiz(self, topic: str, difficulty: str = "medium") -> Dict[str, Any]:
        """Generate physics quiz"""
        topic_lower = topic.lower()
        
        # Check for specific knowledge
        for key, knowledge in self.physics_knowledge.items():
            if key in topic_lower:
                return {
                    "quiz": knowledge["quiz"],
                    "topic": topic,
                    "difficulty": difficulty,
                    "success": True
                }
        
        # Determine quiz difficulty
        if difficulty == "easy":
            options = ["Option A", "Option B", "Option C", "Option D"]
            correct = "A"
        elif difficulty == "hard":
            options = [
                f"Complex option A about {topic}",
                f"Detailed option B regarding {topic}",
                f"Technical option C involving {topic}",
                f"Advanced option D concerning {topic}"
            ]
            correct = "C"
        else:  # medium
            options = [
                f"A basic principle of {topic}",
                f"A common application of {topic}",
                f"A key formula in {topic}",
                f"A fundamental concept in {topic}"
            ]
            correct = "D"
        
        # Create quiz
        quiz_text = f"""**Physics Quiz: {topic.title()}**

**Question:** What is a key aspect of {topic} in physics?

**Options:**
A) {options[0]}
B) {options[1]}
C) {options[2]}
D) {options[3]}

**Correct Answer:** {correct}

**Explanation:** Understanding {topic} is essential in physics as it relates to fundamental principles of matter, energy, and their interactions."""
        
        return {
            "quiz": quiz_text,
            "topic": topic,
            "difficulty": difficulty,
            "success": True
        }