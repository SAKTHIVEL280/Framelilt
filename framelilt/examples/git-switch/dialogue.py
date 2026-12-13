import json

lines = [
    ("hook", "Back to that branch?", "Back to/that *branch?*"),
    (
        "sequence",
        "You don't have to type that whole name again.",
        "Skip the/*long name.*",
    ),
    (
        "sequence",
        "Say you just switched from your checkout branch to main.",
        "Checkout branch/→ *main*",
    ),
    (
        "sequence",
        "To jump back, type git switch, a space, and a dash.",
        "One space./*One dash.*",
    ),
    ("sequence", "That dash means the previous branch.", "Back on/*checkout.*"),
    (
        "sequence",
        "Run the same command again, and you're back on main.",
        "Same command./*Back on main.*",
    ),
    (
        "sequence",
        "Think of it as a toggle for your last two branches.",
        "*git switch -*",
    ),
]
json.dump(
    [dict(stage=s, say=a, subtitle=a, caption=c, cues=[]) for s, a, c in lines],
    open("story.json", "w"),
)
