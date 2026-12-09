"""
This file handles the categorization by topic for chunks inside documents, based on their attributing heading path. Here is how it works:
1. Get the memory of topics
2. Pass the heading path and memory to LLM
3. LLM makes judgment call. If the heading path belongs to a previously mentioned topic classify as such. Otherwise add a new topic to memory
"""

from config import GENERATION_MODEL, open_router_client, supabase_client

from .models import Chunk, Course, Document

CATEGORIZATION_PROMPT = """
Here is a list of headings from a {course} course: {headings}
Here is the list of existing topics: {topics}
Content: {extract}

If these headings or the sample do not cover subject matter a student would learn and be examined on (for example administration, schedules or a table of contents), reply with exactly: NONE
If these headings or the sample belong to one of the existing topics, reply with that topic's name exactly as written.
Otherwise, reply with a new topic name of a couple of words, in English.
Reply with the topic name only.
"""

# Get the list of existing topics
def get_topics(course: Course) -> list[str]:
    """Query the database to get the list of topics"""
    rows = (
        supabase_client.table("course_topics_view")
        .select("topic")
        .eq("course", course.value)
        .execute()
    .data)
    
    topics = []
    
    for r in rows:
        topics.append(r["topic"]) # type: ignore
    
    return topics

# Ask LLM to categorize a group of headings
def ask_topic(course: Course, headings: list[str], topics: list[str], extract: str) -> str:
    """Pass the prompt to the generation model with the course, headings and topics as context"""
    prompt = CATEGORIZATION_PROMPT.format(course=course.value, headings=headings, extract=extract, topics=topics)
    response = open_router_client.chat.send(
        model=GENERATION_MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    
    content: str = response.choices[0].message.content # type: ignore
    return content.strip()

# General method
def categorize(sample: Document) -> None:
    assert sample.chunks is not None

    topics = get_topics(sample.course)
    
    groups: dict[str, list[Chunk]] = {}
    
    # Group the chunks by heading parent
    for c in sample.chunks:
        parent = c.heading_path.split(" > ")[0] if c.heading_path else sample.title
        
        if parent not in groups:
            groups[parent] = []
        groups[parent].append(c)

    # Assign the topic to chunks
    for parent, chunks in groups.items():
        headings = list({c.heading_path or parent for c in chunks})
        extract = "\n".join(c.content for c in chunks)[:1500]
        topic = ask_topic(sample.course, headings, topics, extract)
        
        if topic.strip().upper() == "NONE":
            topic = None
        elif topic not in topics:
            topics.append(topic)
        
        for c in chunks:
            c.topic = topic