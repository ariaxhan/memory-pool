#!/usr/bin/env python3
"""
Seed the Synthesis Pool with comprehensive therapeutic journey data.
This creates a coherent narrative of trauma processing and growth over ~6 months.
"""

import sys
from pathlib import Path
from datetime import date, timedelta

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from operations import feed_memory, harvest_synthesis, observe_pool

# Timeline: 6 months of therapeutic journey
BASE_DATE = date(2024, 7, 1)

def days_ago(n):
    return BASE_DATE + timedelta(days=n)

# ============================================================
# MEMORY MATTER - A therapeutic journey narrative
# ============================================================

MEMORIES = [
    # WEEK 1-2: Initial Crisis & Recognition
    {
        "date": days_ago(0),
        "confidence": "exact",
        "source": "journal",
        "raw": "First therapy session today. Dr. Chen asked me to describe what brought me here. I couldn't stop crying. Twenty years of carrying this and I finally said it out loud. The abuse wasn't my fault. I keep repeating it but I don't believe it yet.",
        "layers": "self|relational",
        "tags": "therapy,breakthrough,dr_chen,abuse",
        "toxicity": 5,
        "nutrient": 4
    },
    {
        "date": days_ago(3),
        "confidence": "exact",
        "source": "journal",
        "raw": "Nightmares again. Mom called and I couldn't pick up. The sound of her voice on the voicemail made my chest tight. She doesn't know why I've been distant. How do you tell your mother that her husband - my stepfather - the man she chose over me...",
        "layers": "relational|self",
        "tags": "family,mom,nightmares,avoidance",
        "toxicity": 5,
        "nutrient": 2
    },
    {
        "date": days_ago(7),
        "confidence": "exact",
        "source": "therapy",
        "raw": "Dr. Chen introduced EMDR today. We didn't do a full session, just preparation. She explained how trauma gets stuck in the body, how the nervous system keeps replaying danger even when we're safe. I felt seen for the first time in years.",
        "layers": "self",
        "tags": "therapy,emdr,dr_chen,body,learning",
        "toxicity": 2,
        "nutrient": 5
    },
    {
        "date": days_ago(10),
        "confidence": "exact",
        "source": "journal",
        "raw": "Sarah noticed something was different. She asked if I was okay and I actually told her - not everything, but that I started therapy. She held my hand and said she was proud of me. I don't know why that made me cry more than the hard stuff.",
        "layers": "relational|self",
        "tags": "sarah,support,vulnerability,friendship",
        "toxicity": 1,
        "nutrient": 5
    },

    # WEEK 3-4: Diving Deeper
    {
        "date": days_ago(14),
        "confidence": "exact",
        "source": "therapy",
        "raw": "First real EMDR session. We worked on the memory of him coming into my room. I thought I would break apart but I didn't. The memory is still there but it feels... further away? Like watching it on a screen instead of being in it.",
        "layers": "self",
        "tags": "therapy,emdr,processing,breakthrough",
        "toxicity": 4,
        "nutrient": 5
    },
    {
        "date": days_ago(18),
        "confidence": "exact",
        "source": "journal",
        "raw": "Realized I've been holding my breath my whole life. Literally. Dr. Chen pointed out I was barely breathing during our session. Started practicing box breathing. Four counts in, hold, out, hold. Such a simple thing but it feels revolutionary.",
        "layers": "self|environmental",
        "tags": "breathing,body,awareness,practice",
        "toxicity": 1,
        "nutrient": 4
    },
    {
        "date": days_ago(21),
        "confidence": "exact",
        "source": "journal",
        "raw": "Bad day. Saw someone who looked like him at the grocery store. Full panic attack in the cereal aisle. Had to leave my cart and sit in the car for an hour. I'm so tired of being ambushed by my own nervous system.",
        "layers": "self|environmental",
        "tags": "trigger,panic,flashback,frustration",
        "toxicity": 5,
        "nutrient": 2
    },
    {
        "date": days_ago(25),
        "confidence": "exact",
        "source": "therapy",
        "raw": "Talked about the grocery store incident. Dr. Chen helped me see that the panic attack wasn't a failure - my body was trying to protect me. We worked on a grounding protocol: 5 things I see, 4 I hear, 3 I touch, 2 I smell, 1 I taste. Simple anchors to the present.",
        "layers": "self",
        "tags": "therapy,grounding,coping,dr_chen,tools",
        "toxicity": 2,
        "nutrient": 5
    },

    # MONTH 2: Processing & Patterns
    {
        "date": days_ago(35),
        "confidence": "exact",
        "source": "journal",
        "raw": "I've been thinking about Alex. Our relationship ended two years ago but I'm starting to see why I stayed so long despite the red flags. The familiar feeling of walking on eggshells, of making myself small. I was recreating what I knew.",
        "layers": "relational|self",
        "tags": "alex,patterns,relationships,insight",
        "toxicity": 3,
        "nutrient": 5
    },
    {
        "date": days_ago(40),
        "confidence": "exact",
        "source": "therapy",
        "raw": "We mapped out my relationship patterns today. Every partner, every close friendship - I've been choosing people who need rescuing because it lets me avoid my own needs. If I'm focused on fixing them, I don't have to feel my own brokenness.",
        "layers": "relational|self",
        "tags": "therapy,patterns,relationships,codependency",
        "toxicity": 3,
        "nutrient": 5
    },
    {
        "date": days_ago(45),
        "confidence": "exact",
        "source": "journal",
        "raw": "Mom called again. I answered this time. We talked about nothing - weather, her garden, the neighbor's dog. But underneath I felt this simmering rage. She still doesn't know. Part of me wants to protect her from the truth, part of me is furious she didn't see it.",
        "layers": "relational",
        "tags": "mom,family,anger,secrets",
        "toxicity": 4,
        "nutrient": 3
    },
    {
        "date": days_ago(50),
        "confidence": "exact",
        "source": "therapy",
        "raw": "Dr. Chen asked what I would say to my mother if there were no consequences. I wrote a letter I'll never send. Thirteen pages. The rage that came out surprised me - I didn't know I had that much anger. But underneath the anger was grief. So much grief.",
        "layers": "relational|self",
        "tags": "therapy,mom,letter,anger,grief",
        "toxicity": 4,
        "nutrient": 5
    },

    # MONTH 3: The Hard Middle
    {
        "date": days_ago(60),
        "confidence": "exact",
        "source": "journal",
        "raw": "Everything feels worse. Dr. Chen warned me about this - the therapeutic process can feel like things are getting harder before they get better. It's like cleaning out a wound. You have to expose it to air, feel the sting, before it can heal properly.",
        "layers": "self",
        "tags": "process,pain,healing,trust",
        "toxicity": 4,
        "nutrient": 4
    },
    {
        "date": days_ago(65),
        "confidence": "exact",
        "source": "journal",
        "raw": "Spent the whole weekend in bed. Not depression exactly - more like my body demanding rest. Sarah brought soup and didn't ask questions. She just sat with me. I don't know what I did to deserve a friend like her.",
        "layers": "self|relational",
        "tags": "rest,sarah,support,body",
        "toxicity": 2,
        "nutrient": 4
    },
    {
        "date": days_ago(70),
        "confidence": "exact",
        "source": "therapy",
        "raw": "Breakthrough today. We were doing EMDR on the worst memory - the night I told my mom and she didn't believe me. Mid-session, I suddenly felt my 8-year-old self separate from my adult self. I could comfort her. Tell her she would survive. That she would find people who believe her.",
        "layers": "self",
        "tags": "therapy,emdr,inner_child,breakthrough,healing",
        "toxicity": 3,
        "nutrient": 5
    },
    {
        "date": days_ago(75),
        "confidence": "exact",
        "source": "journal",
        "raw": "Started a morning ritual. Wake up, box breathing, look in the mirror and say 'I believe you.' It feels ridiculous but also necessary. Re-parenting myself. Giving adult me the words child me needed to hear.",
        "layers": "self",
        "tags": "ritual,practice,self_care,inner_child",
        "toxicity": 1,
        "nutrient": 5
    },

    # MONTH 4: Integration & Boundaries
    {
        "date": days_ago(90),
        "confidence": "exact",
        "source": "journal",
        "raw": "Had lunch with Mom. For the first time, I noticed her patterns too. The way she dismisses uncomfortable topics, changes the subject, makes herself the victim. She's not evil - she's someone who never learned to face hard truths. I feel something shifting from rage to... sadness? Pity?",
        "layers": "relational|self",
        "tags": "mom,insight,compassion,boundaries",
        "toxicity": 2,
        "nutrient": 5
    },
    {
        "date": days_ago(95),
        "confidence": "exact",
        "source": "therapy",
        "raw": "Practiced boundary-setting with Dr. Chen. Role-played a conversation where someone crosses a line. My instinct is still to freeze, accommodate, disappear. But I'm learning new words: 'That doesn't work for me.' 'I need to step away.' 'Let me think about that.'",
        "layers": "self|relational",
        "tags": "therapy,boundaries,practice,communication",
        "toxicity": 1,
        "nutrient": 5
    },
    {
        "date": days_ago(100),
        "confidence": "exact",
        "source": "journal",
        "raw": "Set my first real boundary with Mom. She asked why I never visit for holidays. I said I wasn't ready, and when she pushed, I said 'I need you to respect that I'm not ready to explain.' She got upset but I didn't cave. I'm still shaking but also proud.",
        "layers": "relational|self",
        "tags": "mom,boundary,victory,growth",
        "toxicity": 3,
        "nutrient": 5
    },
    {
        "date": days_ago(105),
        "confidence": "exact",
        "source": "journal",
        "raw": "Jamie from work asked me out. I said no - kindly but clearly. Six months ago I would have said yes out of obligation, fear of disappointing, inability to take up space. Now I can feel my own 'no' and honor it. Small thing, huge shift.",
        "layers": "relational|self|work",
        "tags": "jamie,boundaries,dating,work,growth",
        "toxicity": 1,
        "nutrient": 5
    },

    # MONTH 5: Deeper Healing
    {
        "date": days_ago(120),
        "confidence": "exact",
        "source": "therapy",
        "raw": "We've been working on body-based healing. Somatic experiencing. My body holds so much - shoulders perpetually raised, jaw clenched, stomach in knots. Today we just focused on my hands. Letting them unclench. Feeling safe enough to let go.",
        "layers": "self",
        "tags": "therapy,somatic,body,healing",
        "toxicity": 1,
        "nutrient": 5
    },
    {
        "date": days_ago(125),
        "confidence": "exact",
        "source": "journal",
        "raw": "Went back to the grocery store where I had the panic attack. Walked down the cereal aisle. Heart racing but I stayed present. 5-4-3-2-1 grounding. I bought cereal. Stood there and ate a bowl at home feeling like I'd climbed a mountain.",
        "layers": "self|environmental",
        "tags": "exposure,victory,grounding,growth",
        "toxicity": 2,
        "nutrient": 5
    },
    {
        "date": days_ago(130),
        "confidence": "exact",
        "source": "journal",
        "raw": "Had a dream about him for the first time in weeks. But this time, dream-me spoke up. Said 'Stop. You don't get to do this.' Woke up feeling powerful instead of powerless. My unconscious mind is rewriting the story.",
        "layers": "self",
        "tags": "dreams,healing,power,unconscious",
        "toxicity": 2,
        "nutrient": 5
    },
    {
        "date": days_ago(135),
        "confidence": "exact",
        "source": "therapy",
        "raw": "Dr. Chen said something that stuck: 'You're not just healing from what happened to you. You're building the person you would have been if it hadn't.' Not recovering a lost self - creating a new one. Integration rather than restoration.",
        "layers": "self",
        "tags": "therapy,dr_chen,insight,identity,growth",
        "toxicity": 1,
        "nutrient": 5
    },

    # MONTH 6: Present Day - Continued Growth
    {
        "date": days_ago(150),
        "confidence": "exact",
        "source": "journal",
        "raw": "Six months since I started this journey. Read back through my early journal entries. The person who wrote those words was drowning. I'm not fixed - I don't think that's the point - but I can swim now. Some days I can even float.",
        "layers": "self",
        "tags": "reflection,progress,milestone,growth",
        "toxicity": 1,
        "nutrient": 5
    },
    {
        "date": days_ago(155),
        "confidence": "exact",
        "source": "journal",
        "raw": "Sarah and I talked about starting a support group for survivors. Nothing formal, just a space where people can be believed. I don't know if I'm ready to lead something like that but the idea of turning this pain into something that helps others... it matters.",
        "layers": "relational|self",
        "tags": "sarah,support_group,purpose,service",
        "toxicity": 1,
        "nutrient": 5
    },
    {
        "date": days_ago(160),
        "confidence": "exact",
        "source": "therapy",
        "raw": "Last session before Dr. Chen goes on leave. We reviewed our work together. She said I've done hard things that most people avoid their whole lives. I cried - not from pain this time, but from the strange feeling of being witnessed, really seen.",
        "layers": "self|relational",
        "tags": "therapy,dr_chen,completion,witnessed,gratitude",
        "toxicity": 1,
        "nutrient": 5
    },
    {
        "date": days_ago(165),
        "confidence": "exact",
        "source": "journal",
        "raw": "Mom called to tell me my stepfather is sick. Stage 4 cancer. I felt nothing, then everything, then nothing again. I don't owe him forgiveness. I don't owe him my presence. But I do owe myself the space to feel whatever comes up.",
        "layers": "relational|self",
        "tags": "stepfather,cancer,family,complex_emotions",
        "toxicity": 4,
        "nutrient": 4
    },
    {
        "date": days_ago(170),
        "confidence": "exact",
        "source": "journal",
        "raw": "Told Mom I won't be visiting him. She didn't understand - 'But he's dying.' I said 'I know. And I'm choosing my own peace.' She hung up angry. I cried. But I didn't call back to apologize. I didn't abandon myself to comfort her.",
        "layers": "relational|self",
        "tags": "mom,boundary,stepfather,choice,strength",
        "toxicity": 3,
        "nutrient": 5
    },
    {
        "date": days_ago(175),
        "confidence": "exact",
        "source": "journal",
        "raw": "Woke up today feeling something unfamiliar. It took me an hour to name it: peace. Not happiness exactly, not the absence of problems. Just... a quiet center. A sense that I can handle what comes. I didn't know this feeling existed.",
        "layers": "self",
        "tags": "peace,growth,healing,present",
        "toxicity": 0,
        "nutrient": 5
    },
    {
        "date": days_ago(180),
        "confidence": "exact",
        "source": "journal",
        "raw": "Looking at this pool of memories. Six months of feeding it my pain, my insights, my small victories. It holds everything without judgment. The toxins and the nutrients, the fresh wounds and the composting grief. I'm grateful for this practice of witnessing myself.",
        "layers": "self",
        "tags": "reflection,gratitude,practice,pool",
        "toxicity": 1,
        "nutrient": 5
    },
]

# ============================================================
# SYNTHESIS OUTPUTS
# ============================================================

SYNTHESIS = [
    # MEDICINE - Healing practices and insights
    {
        "type": "medicine",
        "derived_from": "therapy sessions",
        "concentration": 5,
        "label": "Grounding Protocol",
        "description": "5-4-3-2-1 sensory grounding technique for panic and dissociation. Anchors consciousness to present moment through deliberate sensory engagement.",
        "application": "Use immediately when triggered, during flashbacks, or when dissociating. Can be practiced preventatively in calm moments."
    },
    {
        "type": "medicine",
        "derived_from": "inner child work",
        "concentration": 4,
        "label": "Mirror Affirmation Ritual",
        "description": "Daily practice of looking in the mirror and saying 'I believe you' - re-parenting the inner child who was never believed.",
        "application": "Morning ritual, after difficult conversations with family, any time the inner critic activates."
    },
    {
        "type": "medicine",
        "derived_from": "somatic therapy",
        "concentration": 4,
        "label": "Box Breathing Protocol",
        "description": "Four-count breathing technique: inhale 4, hold 4, exhale 4, hold 4. Regulates nervous system from fight/flight/freeze.",
        "application": "Before difficult conversations, during anxiety, as daily practice, before sleep."
    },
    {
        "type": "medicine",
        "derived_from": "boundary work",
        "concentration": 5,
        "label": "Boundary Language Kit",
        "description": "Phrases that honor personal limits without over-explaining: 'That doesn't work for me.' 'I need to step away.' 'Let me think about that.' 'I'm not available for that conversation.'",
        "application": "Any moment when pressure to accommodate threatens self-abandonment."
    },

    # MATERIAL - Foundational insights and structures
    {
        "type": "material",
        "derived_from": "pattern recognition",
        "concentration": 5,
        "label": "Codependency Map",
        "description": "Recognition that choosing partners who need rescuing is a way to avoid personal needs. If focused on fixing others, don't have to feel own brokenness.",
        "application": "Evaluate new relationships and friendships. Notice when rescuing impulse activates."
    },
    {
        "type": "material",
        "derived_from": "therapeutic insight",
        "concentration": 4,
        "label": "Integration vs Restoration",
        "description": "Healing isn't recovering a lost self - it's creating a new one. Building the person you would have been if trauma hadn't happened. Growth, not recovery.",
        "application": "Reframe healing expectations. Release attachment to 'who I used to be.'"
    },
    {
        "type": "material",
        "derived_from": "body awareness",
        "concentration": 3,
        "label": "Body Memory Index",
        "description": "Mapping of where trauma is held: perpetually raised shoulders (hypervigilance), clenched jaw (suppressed voice), stomach knots (chronic anxiety).",
        "application": "Body scan practice. Notice and release. Somatic check-ins throughout day."
    },

    # FUEL - Motivation and energy sources
    {
        "type": "fuel",
        "derived_from": "victories",
        "concentration": 5,
        "label": "Victory Archive",
        "description": "Collection of boundary-setting wins: telling Mom 'I'm not ready', saying no to Jamie, returning to the grocery store, speaking up in the dream.",
        "application": "Review before difficult situations. Evidence that growth is real and boundaries are possible."
    },
    {
        "type": "fuel",
        "derived_from": "support network",
        "concentration": 4,
        "label": "Sarah's Witness",
        "description": "The experience of being held by someone who doesn't need explanations. Sarah's soup, her hand-holding, her quiet presence.",
        "application": "Remember that support exists. Reach out when isolating. Accept help without earning it."
    },
    {
        "type": "fuel",
        "derived_from": "future vision",
        "concentration": 4,
        "label": "Support Group Seed",
        "description": "Vision of creating a space where survivors can be believed. Turning pain into service. Purpose emerging from wound.",
        "application": "Long-term direction. Reminder that this journey can help others."
    },

    # TOXIN - Patterns and wounds still processing
    {
        "type": "toxin",
        "derived_from": "family dynamics",
        "concentration": 4,
        "label": "Mother Wound Complex",
        "description": "Unresolved grief that Mom chose him over me, didn't believe me, still doesn't know the full truth. Rage mixed with grief mixed with protective love.",
        "application": "Acknowledge without forcing resolution. Continue therapy work. Allow all feelings."
    },
    {
        "type": "toxin",
        "derived_from": "trigger responses",
        "concentration": 3,
        "label": "Resemblance Trigger",
        "description": "Panic response activated by people who physically resemble abuser. Grocery store cereal aisle incident.",
        "application": "Recognize as protection, not failure. Use grounding protocol. Gradual exposure with support."
    },
    {
        "type": "toxin",
        "derived_from": "news of illness",
        "concentration": 4,
        "label": "Abuser's Mortality",
        "description": "Complex emotions around stepfather's cancer diagnosis. No obligation to forgive or be present, but feelings remain complicated.",
        "application": "Give space for all feelings. No rush to resolve. Maintain boundaries while processing."
    },
]


def seed_memories():
    """Feed all memory matter to the pool."""
    print("Seeding memory matter...")
    for i, m in enumerate(MEMORIES):
        try:
            result = feed_memory(
                timestamp_actual=m["date"],
                timestamp_confidence=m["confidence"],
                source_type=m["source"],
                raw=m["raw"],
                layers=m["layers"],
                tags=m["tags"],
                toxicity=m["toxicity"],
                nutrient_density=m["nutrient"],
                decay_state="fresh" if i > len(MEMORIES) - 5 else "composting" if i > 5 else "inert",
                auto_name=True
            )
            print(f"  [{i+1}/{len(MEMORIES)}] {result.id}: {result.name or result.raw[:40]}...")
        except Exception as e:
            print(f"  Error on memory {i+1}: {e}")
    print(f"Seeded {len(MEMORIES)} memories.\n")


def seed_synthesis():
    """Harvest all synthesis outputs."""
    print("Seeding synthesis outputs...")
    for i, s in enumerate(SYNTHESIS):
        try:
            result = harvest_synthesis(
                synthesis_type=s["type"],
                derived_from=s["derived_from"],
                concentration=s["concentration"],
                label=s["label"],
                description=s["description"],
                application=s["application"]
            )
            print(f"  [{i+1}/{len(SYNTHESIS)}] {result.id}: {result.label}")
        except Exception as e:
            print(f"  Error on synthesis {i+1}: {e}")
    print(f"Seeded {len(SYNTHESIS)} synthesis outputs.\n")


def seed_pool_states():
    """Record pool state snapshots."""
    print("Recording pool state...")
    try:
        state = observe_pool()
        print(f"  Pool health: {state.health}")
        print(f"  Matter count: {state.matter_count}")
        print(f"  Distress signals: {state.distress_signals}")
    except Exception as e:
        print(f"  Error observing pool: {e}")
    print()


if __name__ == "__main__":
    print("=" * 60)
    print("SYNTHESIS POOL - Therapeutic Journey Seed Data")
    print("=" * 60)
    print()

    seed_memories()
    seed_synthesis()
    seed_pool_states()

    print("=" * 60)
    print("Seeding complete!")
    print("Run: cd frontend-pool && npm run dev")
    print("=" * 60)
