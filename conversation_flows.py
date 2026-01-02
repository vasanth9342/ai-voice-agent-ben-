def get_conversation_flows():
    """Get conversation flows for each sector"""
    return {
        'banking': {
            'opening': "Hi  I hope you’re having a great day and are ready to explore "
    "your options for reclaiming hidden fees on your PCP car finance.",
            'purpose_statement': "Thank you — I'll keep this brief. We've been tasked to speak with people who may have paid more than they should have on car finance agreements, particularly PCP car loans. In many cases, customers weren't clearly told about certain fees or charges built into the finance, which meant they ended up paying more than expected over time. Because of this, some customers are now able to reclaim any excess amounts paid, and in some cases this can run into thousands of pounds. This isn't guaranteed — it simply means the agreement can be checked.",
            'interested': [
                "To see if this is relevant, may I ask: do you currently have a car loan that you're paying off, or have you had one in the past?",
                "Thank you. Was that through a PCP or hire purchase agreement?",
                "That's absolutely fine. Many people don't realise that ongoing PCP agreements can still be reviewed, as long as the finance started after 2007. The check doesn't affect your current payments and there's no cost to look into it.",
                "Just so you know, Immaculate Solutions has been operating for over 25 years and specialises in reviewing car finance agreements and handling the process on behalf of customers.",
                "There's no cost to check and no obligation. They work on a No Win, No Fee basis, meaning you only pay if money is successfully recovered.",
                "If you're happy, I can send you a secure link by text message. It takes about 30 seconds and allows the team to look into your agreement. Would you like me to send that now?"
            ],
            'skeptical': [
                "I completely understand why you'd feel that way. Just to reassure you, this is a review, not a guarantee.",
                "There's no cost to check, no upfront fees, and no obligation.",
                "Immaculate Solutions has been operating for over 25 years, and they only charge if money is successfully recovered.",
                "Would you like to check whether this applies to you, or would you prefer not to continue?"
            ],
            'time_poor': [
                "That's completely fine. I can send a short text link that you can look at whenever it suits you.",
                "It takes about 30 seconds if you decide to complete it.",
                "Would you like me to send that over?"
            ],
            'data_concern': [
                "That's a fair question. Your number comes from UK-compliant marketing data sources and is used in line with data protection regulations.",
                "If you'd rather not receive calls like this, I can remove your details immediately.",
                "Would you like me to do that?"
            ],
            'not_interested': [
                "No problem at all. Thank you for your time, and I won't take this any further.",
                "Have a good day."
            ],
            'past_finance_unsure': [
                "That's very common. If the car was financed after 2007, even if it's fully paid off now, it can often still be checked.",
                "It only takes 30 seconds to submit the details, and the team will confirm whether it's worth progressing.",
                "Would you like me to send you the link?"
            ],
            'wrong_loan_type': [
                "I see. Unfortunately, this particular review applies specifically to PCP and hire purchase agreements.",
                "Regular car loans aren't covered under this scheme.",
                "Thank you for your time though, and have a great day!"
            ],
            'before_2007': [
                "I understand. Unfortunately, this review only applies to agreements taken out after 2007 due to regulatory changes that came into effect then.",
                "Thank you for your time, and have a good day!"
            ],
            'already_claimed': [
                "That's great to hear! Since you've already pursued this, there's nothing further we need to do.",
                "Thank you for your time, and have a lovely day!"
            ],
            'link_sent': [
                "Perfect! I've sent the link to your mobile. You should receive it within the next minute.",
                "The team will review your details and be in touch with the results.",
                "Thank you for your time, and have a great day!"
            ],
            'closing': "Thank you for your time. Have a great day!"
        },
        'real_estate': {
            'opening': "Hello! This is Ankita from City Developers. We're offering 1, 2, and 3 BHK apartments on ECR Road, Chennai, starting from 43 lakhs. Would you be interested in exploring this opportunity?",
            'interested': [
                "Wonderful! What type of property are you looking for - 1BHK, 2BHK, or 3BHK?",
                "What's your preferred budget range for the property?",
                "Would you like to schedule a site visit this weekend?",
                "Perfect! We have excellent options in your range. When would be convenient for a site visit?"
            ],
            'not_interested': [
                "No problem! Do you know any friends or family members looking to buy property in Chennai?",
                "Are you planning to buy in the future? I can keep you updated on new launches."
            ],
            'closing': "Thank you for your interest! We look forward to showing you our properties. Have a great day!"
        },
        'medical': {
            'opening': "Hello! This is Lisa from City Medical Center. We're reaching out about our health checkup packages and insurance verification services. Is this a convenient time to talk?",
            'interested': [
                "Great! Are you looking for routine health checkups or specific medical consultations?",
                "Do you currently have health insurance that we should verify?",
                "What age group are we planning this for - yourself or family members?",
                "Based on your needs, I can recommend the most suitable package. Shall I schedule a consultation?"
            ],
            'not_interested': [
                "I understand. Health is important though - do you know anyone who might benefit from our services?",
                "Would you prefer if I called back during a different season for your annual checkup?"
            ],
            'closing': "Thank you for considering our health services. We'll follow up as discussed. Take care!"
        }
    }


# NEW: Conversation stages specifically for PCP Reclaim (Banking)
def get_banking_pcp_stages():
    """Get structured conversation stages for Banking PCP Reclaim campaign"""
    return {
        'identify_need': {
            'goal': 'Find out if they have/had a car loan',
            'questions': [
                "Do you currently have a car loan that you're paying off, or have you had one in the past?"
            ],
            'next_stage': 'check_eligibility'
        },
        'check_eligibility': {
            'goal': 'Verify loan type (PCP/HP) and timeframe (after 2007)',
            'questions': [
                "Was that through a PCP or hire purchase agreement?",
                "Do you remember roughly when you took out the finance?"
            ],
            'next_stage': 'explain_process'
        },
        'explain_process': {
            'goal': 'Build credibility and explain the no-risk offer',
            'statements': [
                "Just so you know, Immaculate Solutions has been operating for over 25 years",
                "There's no cost to check and no obligation",
                "They work on a No Win, No Fee basis"
            ],
            'next_stage': 'request_consent'
        },
        'request_consent': {
            'goal': 'Get permission to send secure link',
            'questions': [
                "If you're happy, I can send you a secure link by text message. It takes about 30 seconds. Would you like me to send that now?"
            ],
            'next_stage': 'close_call'
        },
        'close_call': {
            'goal': 'Confirm link sent and end positively',
            'statements': [
                "Perfect! I've sent the link to your mobile. You should receive it within the next minute.",
                "The team will review your details and be in touch with the results.",
                "Thank you for your time, and have a great day!"
            ],
            'next_stage': None
        }
    }


# NEW: Decision logic for PCP Reclaim campaign
def get_banking_pcp_decision_logic():
    """Decision points for PCP Reclaim banking flow"""
    return {
        'has_car_finance': {
            'yes': 'check_eligibility',
            'no': 'end_not_relevant',
            'unsure': 'past_finance_unsure'
        },
        'is_pcp_or_hp': {
            'yes': 'explain_process',
            'no': 'end_wrong_type',
            'unsure': 'explain_pcp_definition'
        },
        'after_2007': {
            'yes': 'explain_process',
            'no': 'end_before_2007',
            'unsure': 'assume_yes_and_continue'
        },
        'consent_to_link': {
            'yes': 'send_link_and_close',
            'no': 'thank_and_end'
        },
        'customer_busy': {
            'yes': 'offer_sms_link',
            'no': 'continue_flow'
        },
        'skeptical': {
            'yes': 'provide_reassurance',
            'no': 'continue_flow'
        },
        'data_concern': {
            'yes': 'offer_removal',
            'no': 'continue_flow'
        },
        'already_claimed': {
            'yes': 'end_already_claimed',
            'no': 'continue_flow'
        }
    }


# NEW: Response templates for different scenarios
def get_banking_pcp_responses():
    """Response templates for PCP Reclaim scenarios"""
    return {
        'ongoing_pcp': "That's absolutely fine. Many people don't realise that ongoing PCP agreements can still be reviewed, as long as the finance started after 2007. The check doesn't affect your current payments and there's no cost to look into it. Would you like the team to review it for you?",
        
        'past_finance_unsure': "That's very common. If the car was financed after 2007, even if it's fully paid off now, it can often still be checked. It only takes 30 seconds to submit the details, and the team will confirm whether it's worth progressing. Would you like me to send you the link?",
        
        'skeptical_response': "I completely understand why you'd feel that way. Just to reassure you, this is a review, not a guarantee. There's no cost to check, no upfront fees, and no obligation. Immaculate Solutions has been operating for over 25 years, and they only charge if money is successfully recovered. Would you like to check whether this applies to you?",
        
        'time_poor_response': "That's completely fine. I can send a short text link that you can look at whenever it suits you. It takes about 30 seconds if you decide to complete it. Would you like me to send that over?",
        
        'data_concern_response': "That's a fair question. Your number comes from UK-compliant marketing data sources and is used in line with data protection regulations. If you'd rather not receive calls like this, I can remove your details immediately. Would you like me to do that?",
        
        'not_interested_response': "No problem at all. Thank you for your time, and I won't take this any further. Have a good day.",
        
        'wrong_loan_type': "I see. Unfortunately, this particular review applies specifically to PCP and hire purchase agreements. Regular car loans aren't covered under this scheme. Thank you for your time though, and have a great day!",
        
        'before_2007': "I understand. Unfortunately, this review only applies to agreements taken out after 2007 due to regulatory changes that came into effect then. Thank you for your time, and have a good day!",
        
        'already_claimed': "That's great to hear! Since you've already pursued this, there's nothing further we need to do. Thank you for your time, and have a lovely day!",
        
        'link_sent_confirmation': "Perfect! I've sent the link to your mobile. You should receive it within the next minute. The team will review your details and be in touch with the results. Thank you for your time, and have a great day!",
        
        'opt_out_confirmation': "No problem at all. I've removed your details from our system. You won't receive any further calls from us. Thank you, and have a good day."
    }