from PIL import Image, ImageDraw, ImageFont

W, H = 1400, 1050
img = Image.new("RGB", (W, H), "#101827")
draw = ImageDraw.Draw(img)

font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
bold_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

title = ImageFont.truetype(bold_path, 38)
heading = ImageFont.truetype(bold_path, 25)
body = ImageFont.truetype(font_path, 21)
small = ImageFont.truetype(font_path, 17)

draw.text((55, 35), "CONTEXTCON HACKATHON", font=title, fill="#ffffff")
draw.text((55, 90), "AI-Powered Account Takeover Detection", font=heading, fill="#9db7dc")
draw.rounded_rectangle((50, 145, 1350, 300), radius=18, fill="#183b35")
draw.text((85, 170), "FINAL DECISION: BLOCK_TRANSACTION", font=heading, fill="#76e3ae")
draw.text((85, 220), "RISK SCORE: 210 / 100     |     TRANSACTION: $5,000", font=body, fill="#ffffff")

draw.text((60, 335), "AGENT RESULTS", font=heading, fill="#ffffff")
agents = [
    "Login Monitor Agent: SUSPICIOUS",
    "Behavior Monitor Agent: SUSPICIOUS",
    "Transaction & Recovery Agent: SUSPICIOUS",
    "Risk Decision Agent: BLOCK_TRANSACTION",
]
y = 380
for line in agents:
    draw.text((80, y), "• " + line, font=body, fill="#e4eaf3")
    y += 42

draw.text((60, 565), "MEKO SHARED MEMORY — RETRIEVED AND MATCHED", font=heading, fill="#76e3ae")
draw.rounded_rectangle((55, 610, 1345, 765), radius=14, fill="#202f46")
draw.multiline_text(
    (80, 635),
    "SYNTHETIC TEST PATTERN:\nNew device login + password/MFA reset + unusual-location transaction.\nRetrieved Meko promoted attacker pattern matched successfully.",
    font=body, fill="#ffffff", spacing=12
)

draw.text((60, 800), "CORRELATION RULES MATCHED", font=heading, fill="#ffffff")
rules = [
    "1. Password/MFA reset followed by new-device login",
    "2. New-device login + unusual location + high-value transaction",
    "3. Repeated failed logins + recovery request + new payee",
]
y = 845
for rule in rules:
    draw.text((80, y), rule, font=small, fill="#e4eaf3")
    y += 34

draw.text((60, 985), "Event: EVT-E209DA2364 | Synthetic demonstration | Outcome: Pending confirmation",
          font=small, fill="#aab8cc")

img.save("attack-trace.png")
print("Created attack-trace.png")
