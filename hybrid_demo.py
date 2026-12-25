from pytermix import Terminal, Theme, THEMES

print("Available themes:", ", ".join(THEMES))

classic = Terminal(mode="classic", theme="midnight")
classic.print("PyTermix Hybrid — classic mode")

window = Terminal(
    mode="window",
    title="PyTermix Developer Console",
    theme="cyberpunk",
    border_color="#00D9FF",
    window_controls=True,
    width=68,
)
window.print("Application started!")
window.print("Theme: Cyberpunk")
window.print("Status: Ready")
