"""
Basic usage examples for the speech-to-action router.
"""

from speech_to_action import SpeechRouter


def main():
    """Demonstrate basic routing functionality."""
    router = SpeechRouter()

    # Example transcripts
    examples = [
        "Hey schedule a team sync with Ali and Hamza tomorrow at 3pm for an hour",
        "Search for recent papers on diffusion models",
        "Send an email to John about the project update",
        "What's on my calendar today",
        "Take a note remember to buy groceries",
        "Add a task to review the PR by Friday",
        "Run the Python script in the utils folder",
        "Turn up the volume",
        "Hi there how are you doing",
        "open the file",
    ]

    print("=" * 60)
    print("Speech-to-Action Router - Basic Examples")
    print("=" * 60)

    for transcript in examples:
        print(f"\nInput: {transcript}")
        print("-" * 40)

        result = router.route(transcript)
        print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
