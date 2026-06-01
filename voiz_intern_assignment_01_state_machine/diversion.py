DIVERSION_UTTERANCES = {
    1: [
        "I understand, but let's focus back on resolving your account today.",
        "Thanks for sharing that, though we do need to discuss your outstanding balance.",
        "I appreciate your point, but let's get back to the matter of your payment."
    ],
    2: [
        "We must stick to the topic of your unpaid invoice. How would you like to settle this?",
        "Let's focus on resolving this debt so we can update your account status.",
        "I need you to focus on the payment options we are discussing right now."
    ],
    3: [
        "Since we aren't making progress, let's look at scheduling a formal callback.",
        "If you cannot discuss the payment now, let's set a time to talk later this week.",
        "Let's wrap this up and schedule a time when you can focus on resolving this account."
    ]
}

class DiversionRecovery:
    # Initializes the diversion recovery tracker, resetting index pointers for each severity level to 0.
    def __init__(self):
        self.indices = {1: 0, 2: 0, 3: 0}

    # Retrieves and cycles through the next re-engagement utterance based on the current diversion count level.
    def get_utterance(self, diversion_count: int) -> str:
        # Determine level: 1 for count 1, 2 for count 2, 3 for count 3 and beyond
        level = min(max(1, diversion_count), 3)
        utterances = DIVERSION_UTTERANCES[level]
        
        current_idx = self.indices[level]
        utterance = utterances[current_idx]
        
        # Increment index and cycle back to 0 if it exceeds the list size
        self.indices[level] = (current_idx + 1) % len(utterances)
        
        return utterance
