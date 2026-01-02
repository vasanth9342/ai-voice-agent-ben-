import os
import requests
from dotenv import load_dotenv

load_dotenv()

class ElevenLabsVoiceFinder:
    """Find available UK English voices from ElevenLabs"""
    
    def __init__(self):
        self.api_key = os.getenv('ELEVENLABS_API_KEY')
        self.base_url = "https://api.elevenlabs.io/v1"
        
        if not self.api_key:
            print("❌ No ELEVENLABS_API_KEY found in .env file")
            return
        
        print(f"✅ API Key loaded: {self.api_key[:10]}...")
    
    def list_all_voices(self):
        """Get all available voices from your ElevenLabs account"""
        if not self.api_key:
            return None
        
        url = f"{self.base_url}/voices"
        headers = {
            "Accept": "application/json",
            "xi-api-key": self.api_key
        }
        
        try:
            print(f"\n{'='*60}")
            print("FETCHING AVAILABLE VOICES FROM ELEVENLABS")
            print(f"{'='*60}\n")
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                voices = data.get('voices', [])
                
                print(f"✅ Found {len(voices)} voices in your account\n")
                
                # Filter for UK/British voices
                uk_voices = []
                
                for voice in voices:
                    voice_id = voice.get('voice_id')
                    name = voice.get('name')
                    labels = voice.get('labels', {})
                    accent = labels.get('accent', 'Unknown')
                    age = labels.get('age', 'Unknown')
                    gender = labels.get('gender', 'Unknown')
                    use_case = labels.get('use_case', 'Unknown')
                    
                    # Check if it's a British/UK voice
                    is_uk = 'british' in accent.lower() or 'english' in accent.lower()
                    
                    if is_uk or 'british' in name.lower() or 'english' in name.lower():
                        uk_voices.append({
                            'voice_id': voice_id,
                            'name': name,
                            'accent': accent,
                            'age': age,
                            'gender': gender,
                            'use_case': use_case
                        })
                
                # Display UK voices
                if uk_voices:
                    print(f"🇬🇧 UK/BRITISH VOICES ({len(uk_voices)} found):")
                    print(f"{'='*60}\n")
                    
                    for i, voice in enumerate(uk_voices, 1):
                        print(f"{i}. NAME: {voice['name']}")
                        print(f"   Voice ID: {voice['voice_id']}")
                        print(f"   Accent: {voice['accent']}")
                        print(f"   Gender: {voice['gender']}")
                        print(f"   Age: {voice['age']}")
                        print(f"   Use Case: {voice['use_case']}")
                        print()
                else:
                    print("⚠️  No UK/British voices found in filtered results")
                    print("   Showing ALL voices instead:\n")
                    
                    for i, voice in enumerate(voices[:10], 1):
                        labels = voice.get('labels', {})
                        print(f"{i}. NAME: {voice.get('name')}")
                        print(f"   Voice ID: {voice.get('voice_id')}")
                        print(f"   Accent: {labels.get('accent', 'Unknown')}")
                        print(f"   Gender: {labels.get('gender', 'Unknown')}")
                        print()
                
                return voices
            else:
                print(f"❌ Error: {response.status_code}")
                print(f"Response: {response.text}")
                return None
                
        except Exception as e:
            print(f"❌ Error: {type(e).__name__}: {e}")
            return None
    
    def test_voice(self, voice_id, voice_name="Test Voice"):
        """Test a specific voice with sample banking text"""
        if not self.api_key:
            print("❌ No API key available")
            return None
        
        # UK banking conversation sample
        test_text = "Good afternoon, this is an automated call made on behalf of Immaculate Solutions, based in London. My name is Alex. We've been tasked to speak with people who may have paid more than they should have on PCP car finance agreements."
        
        url = f"{self.base_url}/text-to-speech/{voice_id}"
        
        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": self.api_key
        }
        
        data = {
            "text": test_text,
            "model_id": "eleven_turbo_v2_5",
            "voice_settings": {
                "stability": 0.55,
                "similarity_boost": 0.9,
                "style": 0.65,
                "use_speaker_boost": True
            }
        }
        
        try:
            print(f"\n{'='*60}")
            print(f"TESTING VOICE: {voice_name}")
            print(f"Voice ID: {voice_id}")
            print(f"{'='*60}\n")
            
            response = requests.post(url, json=data, headers=headers, timeout=15)
            
            if response.status_code == 200:
                audio_size = len(response.content)
                print(f"✅ Success! Audio generated: {audio_size} bytes")
                
                # Save to file
                filename = f"test_voice_{voice_id[:8]}.mp3"
                with open(filename, 'wb') as f:
                    f.write(response.content)
                print(f"💾 Saved to: {filename}")
                print(f"🔊 Play this file to hear the voice!")
                
                return response.content
            else:
                print(f"❌ Error: {response.status_code}")
                print(f"Response: {response.text}")
                return None
                
        except Exception as e:
            print(f"❌ Error: {type(e).__name__}: {e}")
            return None


# Run the voice finder
if __name__ == "__main__":
    finder = ElevenLabsVoiceFinder()
    
    print("\n" + "="*60)
    print("ELEVENLABS UK VOICE FINDER")
    print("="*60)
    
    # List all voices
    voices = finder.list_all_voices()
    
    if voices:
        print("\n" + "="*60)
        print("RECOMMENDED UK VOICES FOR BANKING:")
        print("="*60)
        print("""
For your PCP car finance reclaim campaign, I recommend:

1. MALE PROFESSIONAL VOICES (British accent):
   - Look for: "British", "English", "Professional", "Mature"
   - Best for: Banking/Finance cold calls
   
2. SETTINGS TO UPDATE IN YOUR .env FILE:
   
   # Replace with chosen Voice ID
   ELEVENLABS_VOICE_ID=<paste_voice_id_here>
   
   # Your API key (keep this)
   ELEVENLABS_API_KEY=sk_ac29c7efd4a37711a429f3efdbe12a0e327370c240e87404

3. COMMON UK VOICE IDs FROM ELEVENLABS LIBRARY:
   - George (British, Professional Male): TxGEqnHWrfWFTfGW9XjX
   - Brian (British, Mature Male): nPczCjzI2devNBz1zQrb
   - Daniel (British, Deep Male): onwK4e9ZLuTAKqWW03F9
   - Clyde (British, Middle-aged): 2EiwWnXFnvU5JabPnv8n
        """)
        
        print("\n" + "="*60)
        print("NEXT STEPS:")
        print("="*60)
        print("""
1. Pick a UK voice from the list above
2. Copy its Voice ID
3. Update your .env file with the new ELEVENLABS_VOICE_ID
4. Restart your Flask application
5. Test the voice in your conversation simulator
        """)
        
        # Ask if user wants to test a voice
        print("\n" + "="*60)
        print("WANT TO TEST A VOICE?")
        print("="*60)
        test_choice = input("\nEnter Voice ID to test (or press Enter to skip): ").strip()
        
        if test_choice:
            # Find voice name
            voice_name = "Unknown"
            for voice in voices:
                if voice.get('voice_id') == test_choice:
                    voice_name = voice.get('name', 'Unknown')
                    break
            
            finder.test_voice(test_choice, voice_name)