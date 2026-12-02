"""Step 3: turn a topic into video ideas, using fill-in-the-blank templates.

This is offline mode: free, and no AI model is used. AI mode is in ai.py.
"""

HOOKS = {
    "question": "Are you making this mistake with {topic}?",
    "mistake": "Stop doing this with {topic}.",
    "tutorial": "Here is how to get started with {topic} in under a minute.",
    "story": "I tried {topic} for 7 days. Here is what happened.",
    "list": "3 things I wish I knew before starting {topic}.",
}

SCRIPTS = {
    "question": ["Name the mistake.", "Show why it hurts.", "Show the fix."],
    "mistake": ["Show the wrong way.", "Explain the cost.", "Show the right way."],
    "tutorial": ["Show the final result.", "Walk through 3 steps.", "Show the result again."],
    "story": ["Say why you tried it.", "Show the hardest moment.", "Reveal the honest result."],
    "list": ["Give thing 1.", "Give thing 2.", "Save the most useful one for last."],
}


def make_ideas(topic: str, preferred_hook: str | None = None, count: int = 3) -> list[dict]:
    """Return video ideas. Your best-performing hook style goes first."""
    topic = " ".join(topic.split())
    styles = list(HOOKS)
    if preferred_hook in styles:
        styles.remove(preferred_hook)
        styles.insert(0, preferred_hook)
    tag = "".join(ch for ch in topic if ch.isalnum() or ch == "_").lower()
    hashtags = [f"#{tag}", f"#{tag}tips", "#creatortips"] if tag else ["#creatortips"]
    return [
        {
            "style": style,
            "hook": HOOKS[style].format(topic=topic),
            "script": SCRIPTS[style] + ["Ask viewers one clear question to answer in the comments."],
            "caption": f"{HOOKS[style].format(topic=topic)} Save this for later.",
            "hashtags": hashtags,
        }
        for style in styles[:count]
    ]
