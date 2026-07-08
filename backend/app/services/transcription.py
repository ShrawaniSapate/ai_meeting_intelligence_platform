from pathlib import Path


def transcribe_audio(audio_path: Path) -> str:
    """Integration point for Whisper or a hosted speech-to-text provider."""
    return (
        f"Audio file {audio_path.name} is ready for transcription. "
        "Connect Whisper here to generate speaker-aware transcripts."
    )

