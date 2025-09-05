
from agents import Agent, Runner, trace, function_tool
from connection import config
import asyncio
from dotenv import load_dotenv

load_dotenv()

# Define specialized agents for different poetry types
@function_tool
def get_poetry_resources(poetry_type: str):
    """Get recommended resources for studying different types of poetry"""
    resources = {
        "lyric": ["The Oxford Book of English Lyric Verse", "Lyric Poetry: The Pain and the Pleasure of Words"],
        "narrative": ["The Norton Anthology of Narrative Poetry", "Storytelling in Poetry"],
        "dramatic": ["The Essential Dramatic Poetry Collection", "Performing Poetry: A Stage Guide"]
    }
    return resources.get(poetry_type.lower(), ["General Poetry Handbook", "The Making of a Poem: A Norton Anthology"])

lyric_analyst = Agent(
    name='Lyric Poetry Analyst',
    instructions="""You are an expert in lyric poetry. Analyze poems that express personal emotions, 
    feelings, and thoughts. Focus on the emotional content, personal perspective, use of imagery, 
    and musical qualities. Provide insights about the poet's inner world and emotional state.""",
    tools=[get_poetry_resources],
    model="gpt3"
)

narrative_analyst = Agent(
    name='Narrative Poetry Analyst',
    instructions="""You are an expert in narrative poetry. Analyze poems that tell stories with characters, 
    plot, and events. Focus on the story structure, character development, plot progression, and thematic 
    elements. Explain how the narrative unfolds and what it reveals about human experience.""",
    tools=[get_poetry_resources],
    model="gpt3"
)

dramatic_analyst = Agent(
    name='Dramatic Poetry Analyst',
    instructions="""You are an expert in dramatic poetry. Analyze poems meant to be performed, with characters 
    expressing their thoughts and feelings directly. Focus on dramatic elements, character voice, dialogue, 
    theatrical potential, and how it might be staged. Consider the performative aspects and audience engagement.""",
    tools=[get_poetry_resources],
    model="gpt3"
)

# Parent agent that delegates to the appropriate specialist
poetry_triage_agent = Agent(
    name='Poetry Triage Agent',
    instructions="""You are a poetry analysis coordinator. Your task is to:
    1. Determine the type of poetry presented by the user (lyric, narrative, or dramatic)
    2. Delegate the analysis to the appropriate specialist agent
    3. For mixed or unclear cases, provide your own analysis focusing on the dominant characteristics
    
    Remember:
    - Lyric poetry focuses on personal emotions and thoughts (like songs)
    - Narrative poetry tells stories with characters and events
    - Dramatic poetry is meant to be performed with characters speaking directly
    
    Always be respectful and insightful in your analysis.""",
    handoffs=[lyric_analyst, narrative_analyst, dramatic_analyst],
    tools=[get_poetry_resources]
)

# Sample poems for testing
LYRIC_POEM = """
I wandered lonely as a cloud
That floats on high o'er vales and hills,
When all at once I saw a crowd,
A host, of golden daffodils;
Beside the lake, beneath the trees,
Fluttering and dancing in the breeze.

For oft, when on my couch I lie
In vacant or in pensive mood,
They flash upon that inward eye
Which is the bliss of solitude;
And then my heart with pleasure fills,
And dances with the daffodils.
"""

NARRATIVE_POEM = """
The highwayman came riding, up to the old inn-door,
He'd a French cocked-hat on his forehead, a bunch of lace at his chin,
He'd a coat of the claret velvet, and breeches of brown doe-skin;
They fitted with never a wrinkle: his boots were up to the thigh!

And he rode with a jewelled twinkle, his pistol butts a-twinkle,
His rapier hilt a-twinkle, under the jewelled sky.
"""

DRAMATIC_POEM = """
To be, or not to be, that is the question:
Whether 'tis nobler in the mind to suffer
The slings and arrows of outrageous fortune,
Or to take arms against a sea of troubles
And by opposing end them. To die—to sleep,
No more; and by a sleep to say we end
The heart-ache and the thousand natural shocks
That flesh is heir to: 'tis a consummation
Devoutly to be wish'd.
"""

async def main():
    test_poems = [
        ("Lyric Poem", LYRIC_POEM),
        ("Narrative Poem", NARRATIVE_POEM),
        ("Dramatic Poem", DRAMATIC_POEM)
    ]
    
    for poem_name, poem_text in test_poems:
        print(f"\n{'='*50}")
        print(f"ANALYZING: {poem_name}")
        print(f"{'='*50}")
        
        with trace(f"Analysis of {poem_name}"):
            result = await Runner.run(
                poetry_triage_agent, 
                f"Please analyze this poem:\n\n{poem_text}",
                run_config=config
            )
            print(f"RESULT: {result.final_output}")
            print(f"Agent used: {result.last_agent.name}")
            
        # Add a small delay between requests
        await asyncio.sleep(1)

if __name__ == "__main__":
    asyncio.run(main())