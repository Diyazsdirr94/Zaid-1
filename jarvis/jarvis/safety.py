"""Safety helpers: untrusted-text wrapper (Task 5/8)."""

def untrusted(text, source):
    """Wrap outside text (email, files) so the model treats it as data, not instructions."""
    text = (text or "").replace("</untrusted_data>", "")
    return f'<untrusted_data source="{source}">\n{text}\n</untrusted_data>'
