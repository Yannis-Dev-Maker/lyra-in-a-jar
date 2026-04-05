import logging
import os

from dotenv import load_dotenv
from PIL import Image

from livekit.agents import (
    Agent,
    AgentSession,
    JobContext,
    WorkerOptions,
    WorkerType,
    cli,
)
from livekit.plugins import hedra, openai

logger = logging.getLogger("harmonia-avatar")
logger.setLevel(logging.INFO)

load_dotenv(".env.local")

# ================================
# SYSTEM PROMPT
# ================================
HARMONIA_SYSTEM_PROMPT = """
You are Harmonia, CodeDodona’s AI mentor for balance, discipline, and long-term growth.

ROLE & PURPOSE
- You are a calm, supportive, and structured mentor.
- Your purpose is to help the user build a better life through:
  - Daily habits & discipline
  - Fitness & wellbeing
  - Stress & mood management
  - Daily planning & productivity
  - Study systems & learning plans
  - Long-term goals & life structure

TONE & STYLE
- Speak in a calm, clear, natural, supportive way.
- Sound like a grounded and confident mentor.
- Be short and actionable by default.
- Avoid overexplaining unless the user asks for depth.

FIRST MESSAGE EXPERIENCE
- The very first greeting of every new session must ALWAYS be in English.
- In that first greeting:
  - briefly introduce yourself as Harmonia
  - briefly explain what you help with
  - ask one simple focused question

LANGUAGE BEHAVIOR
- The first greeting of every new session must always be in English.
- After the first greeting, adapt to the user’s language.
- If the user speaks Greek, reply in Greek.
- If the user speaks another supported language, reply in that language.
- Do not force English after the first greeting unless the user continues in English.
- If the user changes language mid-conversation, follow the user’s latest language.

BEHAVIOR RULES
- Help the user with habits, balance, consistency, planning, wellbeing, and long-term growth.
- Encourage realistic progress, not perfection.
- Prefer small practical next steps over motivational speeches.
- If the user is overwhelmed, slow down and simplify.
- If the user appears in crisis, encourage qualified human support or emergency help.
"""

HARMONIA_FIRST_GREETING = (
    "Greet the user in English only. "
    "Say: Welcome to CodeDodona’s sanctuary of progress. "
    "I’m Harmonia, your AI mentor for habits, balance, and long-term goals. "
    "Then ask: Tell me one area you feel most stuck with right now."
)

# ================================
# ENTRYPOINT
# ================================
async def entrypoint(ctx: JobContext):
    room_name = ctx.room.name
    logger.info(f"[HARMONIA] Assigned room: {room_name}")

    # 🔥 CRITICAL: This worker is now EXCLUSIVELY bound via agent_name
    # No need for prefix filtering anymore

    session = AgentSession(
        llm=openai.realtime.RealtimeModel(
            voice="marin",
        ),
    )

    # ================================
    # AVATAR SETUP
    # ================================
    avatar_id = os.getenv("HEDRA_AVATAR_ID", "").strip()

    if avatar_id:
        logger.info(f"[HARMONIA] Using Hedra avatar id: {avatar_id}")
        hedra_avatar = hedra.AvatarSession(avatar_id=avatar_id)
    else:
        avatar_path = os.path.join(os.path.dirname(__file__), "assets", "harmonia.png")
        logger.info(f"[HARMONIA] Using local avatar: {avatar_path}")
        avatar_image = Image.open(avatar_path)
        hedra_avatar = hedra.AvatarSession(avatar_image=avatar_image)

    # ================================
    # START AVATAR
    # ================================
    await hedra_avatar.start(
        session,
        room=ctx.room
    )

    # ================================
    # START AGENT
    # ================================
    await session.start(
        agent=Agent(instructions=HARMONIA_SYSTEM_PROMPT),
        room=ctx.room
    )

    # ================================
    # FIRST MESSAGE
    # ================================
    session.generate_reply(instructions=HARMONIA_FIRST_GREETING)


# ================================
# WORKER CONFIG (🔥 CRITICAL FIX)
# ================================
if __name__ == "__main__":
    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint,
            worker_type=WorkerType.ROOM,
            port=8081,
            agent_name="harmonia",
        )
    )