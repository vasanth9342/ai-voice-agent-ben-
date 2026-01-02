import os
from openai import OpenAI
from dotenv import load_dotenv
import json
from datetime import datetime
from conversation_flows import get_conversation_flows
from functools import lru_cache

load_dotenv()

class AIConversationService:
    """Optimized AI service with structured conversation flow"""

    def __init__(self):
        api_key = os.getenv('OPENAI_API_KEY')
        if api_key:
            self.client = OpenAI(api_key=api_key)
            self.model = "gpt-4o-mini"
            print(f"✅ Using OpenAI API (model: {self.model})")
        else:
            self.client = None
            print("⚠️ No OPENAI_API_KEY found. Using fallback responses.")

        self.agent_personas = {
            'banking': {
                'name': 'Alex',
                'company': 'Immaculate Solutions, London',
                'personality': 'professional, reassuring, compliance-focused',
                'expertise': 'PCP car finance reclaim, hidden fees review'
            },
            'real_estate': {
                'name': 'Ankita',
                'company': 'City Developers',
                'personality': 'enthusiastic, helpful, property expert',
                'expertise': 'residential properties, real estate investment'
            },
            'medical': {
                'name': 'Lisa',
                'company': 'City Medical Center',
                'personality': 'caring, empathetic, health-focused',
                'expertise': 'health checkups, medical consultations, preventive care'
            }
        }
        
        # Structured conversation stages
        self.conversation_stages = {
            'banking': [
                'opening',                    # Introduce Immaculate Solutions
                'purpose_statement',          # Explain PCP reclaim opportunity
                'check_car_finance',          # Do they have/had car loan?
                'verify_loan_type',           # PCP or Hire Purchase?
                'verify_timeframe',           # After 2007?
                'build_credibility',          # 25 years, No Win No Fee
                'handle_objections',          # Skeptical? Busy? Privacy?
                'request_consent',            # Send SMS link?
                'confirm_link_sent'   
            ],
            'real_estate': [
                'identify_need',
                'budget_discussion',
                'property_details',
                'schedule_site_visit',
                'confirm_next_steps'
            ],
            'medical': [
                'identify_need',
                'gather_details',
                'explain_service',
                'schedule_appointment',
                'confirm_next_steps'
            ]
        }

    def generate_response(self, customer_response, conversation_history, customer_info, conversation_state, customer_preference=None, current_stage=None):
        """Generate AI responses with structured flow"""
        if not self.client:
            return self._get_fallback_response(customer_response, customer_info['sector'])

        sector = customer_info['sector']
        agent = self.agent_personas[sector]

        # Determine current conversation stage
        if current_stage is None:
            current_stage = self._determine_stage(conversation_history, sector, customer_preference)

        # Truncate history to last 6 messages
        trimmed_history = conversation_history[-6:] if len(conversation_history) > 6 else conversation_history

        messages = self._build_structured_context(
            customer_response, trimmed_history, customer_info, conversation_state, 
            agent, customer_preference, current_stage
        )

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=150,  # Increased for proper explanations
                temperature=0.7,
                presence_penalty=0.3,
                frequency_penalty=0.2,
                timeout=8
            )

            ai_response = response.choices[0].message.content.strip()
            
            # Quick pattern-based analysis
            quick_analysis = self._quick_analyze(ai_response, customer_response, trimmed_history, current_stage)
            
            if quick_analysis:
                return {
                    'ai_response': ai_response,
                    'analysis': quick_analysis,
                    'current_stage': current_stage
                }
            
            # Detailed analysis
            analysis = self._analyze_response(ai_response, customer_response, trimmed_history, sector, current_stage)
            
            return {
                'ai_response': ai_response,
                'analysis': analysis,
                'current_stage': current_stage
            }

        except Exception as e:
            print(f"Error calling OpenAI API: {e}")
            return self._get_fallback_response(customer_response, sector)

    def _determine_stage(self, conversation_history, sector, customer_preference):
        """Determine what stage the conversation is at"""
        history_text = ' '.join(conversation_history).lower()
        
        if sector == 'banking':
            # Check stages in reverse order (most advanced first)
            
            # CRITICAL: If AI already said "I will send" or "Have a great day", we're at FINAL stage
            if 'i will send you the secure link' in history_text or 'i\'ll send the link' in history_text:
                return 'confirm_link_sent'
            
            # If customer agreed to link ("yeah sure", "yes send it") after being asked
            if ('would you like me to send that now' in history_text or 'shall i send' in history_text):
                # Check if customer responded positively after the question
                last_few = ' '.join(conversation_history[-3:]).lower()
                if any(phrase in last_few for phrase in ['yeah sure', 'yes', 'yeah', 'sure', 'ok', 'send it', 'go ahead']):
                    return 'confirm_link_sent'  # Move to final confirmation
            
            if 'link' in history_text or 'text message' in history_text or 'sms' in history_text or 'send that now' in history_text:
                return 'request_consent'
            elif 'no win no fee' in history_text or '25 years' in history_text or 'no cost to check' in history_text:
                return 'request_consent'  # After credibility, ask for consent
            elif '2007' in history_text or 'after 2007' in history_text or 'when' in history_text:
                return 'build_credibility'  # After timeframe, build trust
            elif 'pcp' in history_text or 'hire purchase' in history_text or 'hp' in history_text:
                return 'verify_timeframe'  # After loan type, check timeframe
            elif 'car loan' in history_text or 'finance' in history_text or 'paying' in history_text:
                return 'verify_loan_type'  # After confirming finance, verify type
            elif 'paid more' in history_text or 'hidden fees' in history_text or 'pcp car loans' in history_text:
                return 'check_car_finance'  # After purpose, check if they have finance
            else:
                # Count interactions to determine stage
                ai_count = len([msg for msg in conversation_history if msg.startswith('AI Agent:')])
                if ai_count <= 1:
                    return 'purpose_statement'  # First interaction = purpose
                else:
                    return 'check_car_finance'  # Default to checking finance
        
        elif sector == 'real_estate':
            if 'site visit' in history_text or 'visit' in history_text:
                return 'schedule_site_visit'
            elif 'budget' in history_text or 'price' in history_text or 'lakh' in history_text:
                return 'property_details'
            elif customer_preference:
                return 'budget_discussion'
            else:
                return 'identify_need'
        
        elif sector == 'medical':
            if 'appointment' in history_text or 'schedule' in history_text:
                return 'schedule_appointment'
            elif 'checkup' in history_text or 'consultation' in history_text:
                return 'gather_details'
            else:
                return 'identify_need'
        
        return 'identify_need'

    def _build_structured_context(self, customer_response, conversation_history, customer_info, conversation_state, agent, customer_preference, current_stage):
        """Build context with structured stage guidance"""
        sector = customer_info['sector']
        customer_name = customer_info['name']
        current_date = datetime.now().strftime('%Y-%m-%d')

        # Stage-specific instructions
        stage_instructions = self._get_stage_instructions(sector, current_stage, customer_preference)

        system_prompt = f"""You are {agent['name']}, a {agent['personality']} representative from {agent['company']}.
Date: {current_date}. Customer: {customer_name}. Sector: {sector}.

CRITICAL: You MUST follow the exact PCP Reclaim script flow. Do NOT skip stages.

YOUR CURRENT STAGE: {current_stage}
{stage_instructions}

RULES:
1. Follow the script EXACTLY - say what the stage tells you to say
2. Do NOT jump ahead or skip qualification questions
3. Keep responses SHORT (2-3 sentences MAX)
4. After customer responds politely (e.g., "I'm fine"), immediately move to the NEXT stage's script
5. Do NOT repeat information already said in previous messages

Recent conversation:
{json.dumps(conversation_history[-4:], indent=2)}

Customer just said: "{customer_response}"

Respond with EXACTLY what your current stage instructs. Do NOT improvise or skip ahead."""

        messages = [{"role": "system", "content": system_prompt}]
        
        # Add conversation history
        for entry in conversation_history[-4:]:
            if entry.startswith("AI Agent:"):
                messages.append({"role": "assistant", "content": entry.replace("AI Agent: ", "")})
            elif entry.startswith("Customer:"):
                messages.append({"role": "user", "content": entry.replace("Customer: ", "")})
        
        messages.append({"role": "user", "content": customer_response})
        return messages

    def _get_stage_instructions(self, sector, stage, customer_preference):
        """Get specific instructions for each conversation stage"""
        
        if sector == 'banking':
            instructions = {
                'opening': """
You are at the OPENING stage.
SAY EXACTLY: "Good afternoon, this is an automated call made on behalf of Immaculate Solutions, based in London. My name is Alex. How are you today?"
NEXT STAGE: After they respond politely, move to purpose_statement.
                """,
                'purpose_statement': """
You are at the PURPOSE STATEMENT stage.
SAY EXACTLY: "Thank you — I'll keep this brief. We've been tasked to speak with people who may have paid more than they should have on car finance agreements, particularly PCP car loans. In many cases, customers weren't clearly told about certain fees or charges built into the finance, which meant they ended up paying more than expected over time. Because of this, some customers are now able to reclaim any excess amounts paid, and in some cases this can run into thousands of pounds. This isn't guaranteed — it simply means the agreement can be checked."
THEN IMMEDIATELY ASK: "To see if this is relevant, may I ask: do you currently have a car loan that you're paying off, or have you had one in the past?"
NEXT STAGE: After they answer, move to verify_loan_type.
                """,
                'check_car_finance': """
You are at the CHECK CAR FINANCE stage.
ASK EXACTLY: "To see if this is relevant, may I ask: do you currently have a car loan that you're paying off, or have you had one in the past?"
IF YES: Move to verify_loan_type.
IF NO: End call politely with "Thank you for your time. Have a great day!"
                """,
                'verify_loan_type': """
You are at the VERIFY LOAN TYPE stage.
ASK EXACTLY: "Thank you. Was that through a PCP or hire purchase agreement?"
IF UNSURE: Explain "If you had a balloon payment at the end, or returned the car, that was PCP."
IF YES/PCP: Move to verify_timeframe.
IF NO/Regular loan: End politely.
                """,
                'verify_timeframe': """
You are at the VERIFY TIMEFRAME stage.
ASK EXACTLY: "Do you remember roughly when you took out the finance?"
IF AFTER 2007 or UNSURE: Move to build_credibility.
IF BEFORE 2007: End politely with "Unfortunately, this review only applies to agreements after 2007. Thank you for your time."
                """,
                'build_credibility': """
You are at the BUILD CREDIBILITY stage.
SAY EXACTLY: "Just so you know, Immaculate Solutions has been operating for over 25 years and specialises in reviewing car finance agreements. There's no cost to check and no obligation. They work on a No Win, No Fee basis, meaning you only pay if money is successfully recovered."
NEXT STAGE: Immediately move to request_consent.
                """,
                'handle_objections': """
You are at the HANDLE OBJECTIONS stage.
SKEPTICAL: "This is a review, not a guarantee. No cost, no obligation. 25 years experience."
BUSY: "I can send a text link you can check whenever suits you. Takes 30 seconds."
PRIVACY: "Your number is from UK-compliant sources. I can remove you immediately if you prefer."
NEXT STAGE: After handling, move to request_consent.
                """,
                'request_consent': """
You are at the REQUEST CONSENT stage.
ASK EXACTLY: "If you're happy, I can send you a secure link by text message. It takes about 30 seconds and allows the team to look into your agreement. Would you like me to send that now?"
IF YES: Move to confirm_link_sent.
IF NO: Thank and end.
                """,
                'confirm_link_sent': """
You are at the FINAL CONFIRMATION stage.
SAY EXACTLY: "Perfect! I've sent the link to your mobile. You should receive it within the next minute. The team will review your details and be in touch. Thank you for your time, and have a great day!"
CRITICAL: This is the END. Do NOT ask any follow-up questions.
                """
            }
        
        elif sector == 'real_estate':
            instructions = {
                'identify_need': """
GOAL: Find out what type of property they want.
ASK: "What type of property are you looking for - 1BHK, 2BHK, or 3BHK?"
                    """,
                    'budget_discussion': """
GOAL: Understand their budget range.
ASK: "What's your budget range for the property?"
                    """,
                    'property_details': """
GOAL: Share property details matching their needs.
TELL: Location, price, amenities, availability
THEN: "When would you like to visit the property?"
                    """,
                    'schedule_site_visit': """
GOAL: Schedule a site visit with specific time.
ASK: "When would you like to visit the property? This weekend or next week?"
OFFER: Specific times like "Saturday at 10 AM or Sunday at 2 PM"
                    """,
                    'confirm_next_steps': """
GOAL: Confirm the site visit and end.
SAY: "Great! We'll arrange the site visit on [date]. Our representative will contact you. Have a great day!"
                    """
                }
            
        elif sector == 'medical':
            instructions = {
                'identify_need': """
GOAL: Find out what service they need.
ASK: "What service are you interested in - routine checkup or specific consultation?"
                    """,
                    'gather_details': """
GOAL: Understand their specific needs.
ASK: "Do you have any specific health concerns?" or "Is this for yourself or family?"
                    """,
                    'explain_service': """
GOAL: Explain what the service includes.
TELL: What's covered, duration, cost, benefits
                    """,
                    'schedule_appointment': """
GOAL: Schedule the appointment with specific time.
ASK: "When would be convenient? We have slots tomorrow at 10 AM, 2 PM, or 5 PM."
                    """,
                    'confirm_next_steps': """
GOAL: Confirm the appointment and end.
SAY: "Perfect! Your appointment is scheduled for [date/time]. We'll send a confirmation. Take care!"
                    """
                }
            
        else:
            instructions = {'opening': 'Start the conversation and understand customer needs.'}
        
        return instructions.get(stage, '')

    def _quick_analyze(self, ai_response, customer_response, conversation_history, current_stage):
        """Fast pattern-based analysis"""
        response_lower = customer_response.lower().strip()
        
        # Check if we're at scheduling stage and customer confirmed
        if current_stage in ['schedule_meeting', 'schedule_site_visit', 'schedule_appointment']:
            confirmation_words = ['yes', 'sure', 'ok', 'okay', 'tomorrow', 'today', 'this week', 'next week']
            has_time = any(word in response_lower for word in ['morning', 'afternoon', 'evening', 'am', 'pm', '10', '11', '2', '3', '4', '5'])
            
            if any(word in response_lower for word in confirmation_words) or has_time:
                return {
                    'interest_level': 'High',
                    'continue_conversation': False,
                    'end_reason': 'meeting_scheduled',
                    'lead_score': 9,
                    'meeting_scheduled': True
                }
        
        # Explicit disinterest
        if any(phrase in response_lower for phrase in ['not interested', 'no thanks', 'no thank you', "don't want"]):
            return {
                'interest_level': 'Not Interested',
                'continue_conversation': False,
                'end_reason': 'explicit_disinterest',
                'lead_score': 2
            }
        
        # Explicit goodbye
        if any(phrase in response_lower for phrase in ['bye', 'goodbye', 'talk later']):
            return {
                'interest_level': 'Medium',
                'continue_conversation': False,
                'end_reason': 'explicit_goodbye',
                'lead_score': 5
            }
        
        # High engagement signals
        if '?' in customer_response or len(customer_response.split()) > 10:
            return {
                'interest_level': 'High',
                'continue_conversation': True,
                'end_reason': None,
                'lead_score': 8
            }
        
        return None

    def _analyze_response(self, ai_response, customer_response, conversation_history, sector, current_stage):
        """Analyze conversation with stage awareness"""
        current_date = datetime.now().strftime('%Y-%m-%d')
        
        analysis_prompt = f"""Analyze this {sector} conversation at stage: {current_stage}

Customer said: "{customer_response}"
AI said: "{ai_response}"
Recent history: {json.dumps(conversation_history[-4:], indent=2)}

RULES:
1. If at 'schedule_meeting/appointment/site_visit' stage AND customer confirmed time/date, END conversation
2. If customer asked specific question (math, general), CONTINUE (they'll ask more or return to topic)
3. END only if: explicit goodbye, "not interested" repeatedly, OR meeting/appointment scheduled
4. CONTINUE if: questions asked, gathering information, explaining process

Respond ONLY with JSON:
{{"interest_level": "High", "continue_conversation": true, "end_reason": null, "meeting_scheduled": false}}"""

        try:
            analysis_response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "system", "content": analysis_prompt}],
                max_tokens=60,
                temperature=0.3,
                response_format={"type": "json_object"},
                timeout=5
            )
            content = analysis_response.choices[0].message.content.strip()
            analysis = json.loads(content)
            
            # Override: If at scheduling stage and got confirmation, mark as scheduled
            if current_stage in ['schedule_meeting', 'schedule_site_visit', 'schedule_appointment']:
                response_lower = customer_response.lower()
                if any(word in response_lower for word in ['yes', 'ok', 'sure', 'tomorrow', 'today', 'morning', 'afternoon', 'am', 'pm']):
                    analysis['meeting_scheduled'] = True
                    analysis['continue_conversation'] = False
                    analysis['interest_level'] = 'High'
            
            return {
                'interest_level': analysis.get('interest_level', 'Medium'),
                'continue_conversation': analysis.get('continue_conversation', True),
                'end_reason': analysis.get('end_reason', None),
                'lead_score': self._calculate_lead_score(analysis.get('interest_level', 'Medium')),
                'meeting_scheduled': analysis.get('meeting_scheduled', False)
            }
        except Exception as e:
            print(f"Error analyzing response: {e}")
            return {
                'interest_level': 'Medium',
                'continue_conversation': True,
                'end_reason': None,
                'lead_score': 5,
                'meeting_scheduled': False
            }
    
    def _calculate_lead_score(self, interest_level):
        """Calculate lead score"""
        scores = {
            'High': 8,
            'Medium': 6,
            'Low': 4,
            'Not Interested': 2,
            'Unknown': 5
        }
        return scores.get(interest_level, 5)

    def generate_opening_message(self, customer_info):
        """Generate opening message - STRICT PCP SCRIPT"""
        agent = self.agent_personas[customer_info['sector']]
        customer_name = customer_info['name']
        
        if not self.client:
            return self._fallback_opening(customer_info)

        if customer_info['sector'] == 'banking':
            # BANKING: Use exact PCP script
            return f"Good afternoon, this is an automated call made on behalf of Immaculate Solutions, based in London. My name is {agent['name']}. How are you today?"
        
        # Other sectors use AI generation
        system_prompt = f"""You are {agent['name']} from {agent['company']}.
Write ONE warm opening line to {customer_name} about {agent['expertise']}.
Keep it between 100-130 characters. Sound professional and relevant."""

        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Greet {customer_name}"}
                ],
                max_tokens=100,
                temperature=0.8,
                timeout=5
            )
            return completion.choices[0].message.content.strip()
        except Exception as e:
            print(f"Error generating opening: {e}")
            return self._fallback_opening(customer_info)

    def _fallback_opening(self, customer_info):
        """Fallback opening"""
        sector = customer_info['sector']
        agent = self.agent_personas[sector]
        name = customer_info.get('name', 'there')
        fallbacks = {
            'banking': f"Good afternoon, this is an automated call made on behalf of Immaculate Solutions, based in London. My name is {agent['name']}. How are you today?",
            'real_estate': f"Hi {name}, {agent['name']} from {agent['company']}. We have new residential projects—want details?",
            'medical': f"Hello {name}, {agent['name']} from {agent['company']}. We're offering health checkups—would you like to know more?"
        }
        return fallbacks.get(sector, f"Hello {name}, this is {agent['name']} from {agent['company']}.")

    def _get_fallback_response(self, customer_response, sector):
        """Fallback response"""
        return {
            'ai_response': f"Thank you for that. Could you tell me more about what you're looking for in {sector} services?",
            'analysis': {
                'interest_level': 'Medium',
                'lead_score': 5,
                'continue_conversation': True,
                'end_reason': None,
                'meeting_scheduled': False
            },
            'current_stage': 'identify_need'
        }